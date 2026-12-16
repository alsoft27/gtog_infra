#!/bin/sh
set -u
export LC_ALL=C

interface=ens3
chain=GTOG-INGRESS
forward_jump='-A FORWARD -j DOCKER-USER'
guard_jump="-A DOCKER-USER -j $chain"

error() {
    printf 'gtog-firewall: ERROR: %s\n' "$*" >&2
    return 1
}

warn() {
    printf 'gtog-firewall: AVISO: %s\n' "$*" >&2
}

policy_rules() {
    case "$1" in
        closed)
            printf '%s\n' \
                "-A $chain -m conntrack --ctstate RELATED,ESTABLISHED -j RETURN" \
                "-A $chain -i $interface -j DROP" \
                "-A $chain -j RETURN"
            ;;
        *) error "política no implementada: $1" ;;
    esac
}

load_filter() {
    filter=$("$1" -w 10 -t filter -S) || error "$1: no se pudo leer la tabla filter"
}

first_rule() {
    printf '%s\n' "$filter" | awk -v chain="$1" '$1 == "-A" && $2 == chain { print; exit }'
}

count_rule() {
    printf '%s\n' "$filter" | awk -v rule="$1" '$0 == rule { count++ } END { print count+0 }'
}

chain_exists() {
    [ "$(count_rule "-N $1")" -eq 1 ]
}

verify_ufw() {
    status=$(ufw status verbose) || { error 'no se pudo consultar UFW'; return 1; }
    if ! printf '%s\n' "$status" | grep -qx 'Status: active'; then
        error 'UFW no está activo'
        return 1
    fi

    # UFW puede ocultar la política configurada al mostrar «disabled (routed)».
    if ! awk -F= '
        BEGIN {
            expected["DEFAULT_INPUT_POLICY"] = "DROP"
            expected["DEFAULT_OUTPUT_POLICY"] = "ACCEPT"
            expected["DEFAULT_FORWARD_POLICY"] = "DROP"
        }
        {
            key = $1
            gsub(/^[[:space:]]+|[[:space:]]+$/, "", key)
            if (!(key in expected)) next
            entries[key]++
            value = $2
            gsub(/^[[:space:]]+|[[:space:]]+$/, "", value)
            if (NF != 2 || (value != expected[key] && value != "\"" expected[key] "\"")) invalid=1
        }
        END {
            for (key in expected) if (entries[key] != 1) invalid=1
            exit invalid
        }
    ' /etc/default/ufw; then
        error 'UFW requiere DEFAULT_INPUT_POLICY=DROP, DEFAULT_OUTPUT_POLICY=ACCEPT y DEFAULT_FORWARD_POLICY=DROP'
        return 1
    fi

    # UFW incluye el forwarding IPv6 de nuevas interfaces en su resumen.
    forwarding=$(sysctl -n net.ipv4.ip_forward net.ipv6.conf.default.forwarding \
        net.ipv6.conf.all.forwarding) || { error 'no se pudo verificar el forwarding'; return 1; }
    if ! printf '%s\n' "$forwarding" | awk '
        !/^[01]$/ { invalid=1 }
        END { exit !(NR == 3 && !invalid) }
    '; then
        error 'valores de forwarding inesperados'
        return 1
    fi
    expected_routed=deny
    if [ "$forwarding" = "$(printf '0\n0\n0')" ]; then
        expected_routed=disabled
    fi
    if ! printf '%s\n' "$status" | awk -v expected="$expected_routed" '
        /^Default:/ && match($0, /[[:alpha:]]+ \(routed\)/) {
            entries++
            correct += substr($0, RSTART, RLENGTH) == expected " (routed)"
        }
        END { exit !(entries == 1 && correct == 1) }
    '; then
        error "estado routed de UFW incoherente: se esperaba $expected_routed"
        return 1
    fi
}

check_base() {
    case "$1" in
        iptables) ufw_prefix=ufw ;;
        ip6tables) ufw_prefix=ufw6 ;;
    esac
    for base_chain in INPUT FORWARD; do
        if [ "$(count_rule "-P $base_chain DROP")" -ne 1 ]; then
            error "$1: se requiere política DROP en $base_chain"
            return 1
        fi
    done
    if [ "$(count_rule '-P OUTPUT ACCEPT')" -ne 1 ]; then
        error "$1: se requiere política ACCEPT en OUTPUT"
        return 1
    fi
    if [ "$(count_rule "-A INPUT -j $ufw_prefix-before-input")" -ne 1 ]; then
        error "$1: falta el recorrido de entrada de UFW"
        return 1
    fi
    if [ "$mode" = closed ] && ! printf '%s\n' "$filter" | awk -v user_chain="$ufw_prefix-user-input" '
        $1 == "-A" && $2 == user_chain && $0 ~ / -j ACCEPT$/ {
            if ($0 !~ / -p tcp( |$)/ || $0 !~ / --dport 22( |$)/) unexpected=1
            else ssh=1
        }
        END { exit !ssh || unexpected }
    '; then
        error "$1: las autorizaciones de entrada de UFW deben limitarse a SSH"
        return 1
    fi
}

check_anchor() {
    anchor_count=$(count_rule "$2")
    if [ "$anchor_count" -gt 1 ] ||
        { [ "$anchor_count" -eq 1 ] && [ "$(first_rule "$1")" != "$2" ]; }; then
        error "$1: salto duplicado o fuera de la primera posición: $2"
        return 1
    fi
}

verify_family() {
    load_filter "$1" && check_base "$1" || return 1
    for anchor_chain in FORWARD DOCKER-USER; do
        case "$anchor_chain" in
            FORWARD) expected_jump=$forward_jump ;;
            DOCKER-USER) expected_jump=$guard_jump ;;
        esac
        if [ "$(count_rule "$expected_jump")" -ne 1 ] ||
            [ "$(first_rule "$anchor_chain")" != "$expected_jump" ]; then
            error "$1: salto ausente, duplicado o fuera de orden en $anchor_chain"
            return 1
        fi
    done
    actual=$(printf '%s\n' "$filter" | awk -v chain="$chain" '
        $1 == "-A" && $2 == chain {
            sub(/--ctstate ESTABLISHED,RELATED /, "--ctstate RELATED,ESTABLISHED ")
            print
        }
    ')
    if [ "$actual" != "$rules" ]; then
        error "$1: reglas de $chain distintas de la política $mode"
        return 1
    fi
}

apply_family() {
    load_filter "$1" && check_base "$1" &&
        check_anchor FORWARD "$forward_jump" && check_anchor DOCKER-USER "$guard_jump" || return 1
    if (verify_family "$1") >/dev/null 2>&1; then
        return 0
    fi
    # Una sola transacción por familia. --noflush limita el reemplazo a nuestra cadena.
    {
        printf '*filter\n'
        if ! chain_exists DOCKER-USER; then
            printf ':DOCKER-USER - [0:0]\n'
        fi
        printf ':%s - [0:0]\n' "$chain"
        printf '%s\n' "$rules"
        if [ "$(count_rule "$guard_jump")" -eq 0 ]; then
            printf -- '-I DOCKER-USER 1 -j %s\n' "$chain"
        fi
        if [ "$(count_rule "$forward_jump")" -eq 0 ]; then
            printf -- '-I FORWARD 1 -j DOCKER-USER\n'
        fi
        printf 'COMMIT\n'
    } | "${1}-restore" -w 10 --noflush || { error "$1: transacción de aplicación fallida"; return 1; }
    verify_family "$1"
}

remove_family() {
    load_filter "$1" || return 1
    if ! chain_exists "$chain"; then
        return 0
    fi
    {
        printf '*filter\n'
        remaining=$(count_rule "$guard_jump")
        while [ "$remaining" -gt 0 ]; do
            printf -- '-D DOCKER-USER -j %s\n' "$chain"
            remaining=$((remaining - 1))
        done
        printf -- '-F %s\n-X %s\nCOMMIT\n' "$chain" "$chain"
    } | "${1}-restore" -w 10 --noflush || { error "$1: transacción de retirada fallida"; return 1; }
    load_filter "$1" || return 1
    if chain_exists "$chain" || [ "$(count_rule "$guard_jump")" -ne 0 ]; then
        error "$1: quedan reglas de GTog después de la retirada"
        return 1
    fi
}

diagnostics() {
    if ! printf '%s\n' "$forwarding" | awk 'NR == 1 && $0 != "1" || NR == 3 && $0 != "0" { exit 1 }'; then
        warn 'el forwarding difiere del diagnóstico inicial (IPv4=1, IPv6 all=0)'
    fi
}

operation=${1:-}
mode=${2:-closed}
case "$operation" in
    apply|verify|remove) ;;
    *) error 'uso: gtog-docker-firewall {apply|verify|remove} [closed]'; exit 2 ;;
esac
if [ "$#" -gt 2 ] || ! rules=$(policy_rules "$mode"); then
    exit 2
fi

# Serializa operaciones propias, incluidas las invocadas por systemd.
exec 9>/run/gtog-docker-firewall.lock || exit 1
flock -w 15 -x 9 || { error 'no se pudo adquirir el bloqueo de GTog'; exit 1; }
if [ "$operation" != remove ]; then
    verify_ufw || exit 1
    ip link show dev "$interface" >/dev/null || { error "interfaz pública ausente: $interface"; exit 1; }
fi

result=0
for family in iptables ip6tables; do
    "${operation}_family" "$family" || result=1
done
if [ "$result" -ne 0 ]; then
    error "falló $operation en al menos una familia; se conservan las transacciones confirmadas"
    exit 1
fi
if [ "$operation" = verify ]; then
    diagnostics
fi
printf 'gtog-firewall: %s %s correcto en IPv4 e IPv6\n' "$operation" "$mode"
