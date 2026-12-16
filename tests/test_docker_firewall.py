import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
FAMILIES = ("iptables", "ip6tables")
FORWARD_JUMP = "-A FORWARD -j DOCKER-USER"
GUARD_JUMP = "-A DOCKER-USER -j GTOG-INGRESS"
UFW_DEFAULTS = 'DEFAULT_INPUT_POLICY="DROP"\nDEFAULT_OUTPUT_POLICY="ACCEPT"\nDEFAULT_FORWARD_POLICY="DROP"\n'


def mock_command(command, arguments):
    root = Path(os.environ["GTOG_TEST_STATE"])
    if command == "ufw":
        assert arguments == ["status", "verbose"]
        print(f"Status: {os.environ['GTOG_TEST_UFW']}")
        print(f"Default: deny (incoming), allow (outgoing), {os.environ['GTOG_TEST_ROUTED']} (routed)")
        return 0
    if command == "sysctl":
        assert arguments == [
            "-n", "net.ipv4.ip_forward", "net.ipv6.conf.default.forwarding",
            "net.ipv6.conf.all.forwarding",
        ]
        if os.environ.get("GTOG_TEST_FAIL_SYSCTL"):
            return 1
        print(os.environ["GTOG_TEST_FORWARDING"])
        return 0
    if command in ("flock", "ip"):
        return 0
    family = command.removesuffix("-restore")
    state = root / family
    lines = state.read_text().splitlines()
    if command == family:
        assert arguments == ["-w", "10", "-t", "filter", "-S"]
        print("\n".join(lines))
        return 0
    assert arguments == ["-w", "10", "--noflush"]
    transaction = sys.stdin.read().splitlines()
    assert transaction[0] == "*filter" and transaction[-1] == "COMMIT"
    if os.environ.get("GTOG_TEST_FAIL_RESTORE") == family:
        return 1

    for row in transaction[1:-1]:
        action, chain, *rule = row.split()
        if action.startswith(":"):
            chain = action[1:]
            lines = [line for line in lines if not line.startswith(f"-A {chain} ")]
            if f"-N {chain}" not in lines:
                lines.insert(3, f"-N {chain}")
        elif action == "-A":
            lines.append(row)
        elif action == "-I":
            assert rule[0] == "1"
            index = next(
                (i for i, line in enumerate(lines) if line.startswith(f"-A {chain} ")),
                len(lines),
            )
            lines.insert(index, " ".join(["-A", chain, *rule[1:]]))
        else:
            raise AssertionError(row)
    state.write_text("\n".join(lines) + "\n")
    with state.with_suffix(".transactions").open("a") as log:
        log.write("\n".join(transaction) + "\n")
    return 0


class FirewallColdBootTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="gtog-firewall-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.defaults = self.root / "ufw-defaults"
        self.defaults.write_text(UFW_DEFAULTS)
        self.script = self.root / "firewall"
        source = (ROOT / "ops/firewall/gtog-docker-firewall.sh").read_text()
        source = source.replace("/run/gtog-docker-firewall.lock", str(self.root / "lock"))
        self.script.write_text(source.replace("/etc/default/ufw", str(self.defaults)))
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        for name in ("ufw", "sysctl", "flock", "ip", *FAMILIES,
                     "iptables-restore", "ip6tables-restore"):
            stub = bin_dir / name
            command = shlex.join([sys.executable, __file__, "--mock", name])
            stub.write_text(f'#!/bin/sh\nexec {command} "$@"\n')
            stub.chmod(0o700)
        self.env = dict(os.environ, PATH=f"{bin_dir}:/usr/bin:/bin",
                        GTOG_TEST_STATE=str(self.root), GTOG_TEST_UFW="active")
        for family, prefix in zip(FAMILIES, ("ufw", "ufw6")):
            (self.root / family).write_text(
                "-P INPUT DROP\n-P OUTPUT ACCEPT\n-P FORWARD DROP\n"
                f"-N {prefix}-before-input\n-N {prefix}-user-input\n-N THIRD-PARTY\n"
                f"-A INPUT -j {prefix}-before-input\n-A FORWARD -j THIRD-PARTY\n"
                f"-A {prefix}-user-input -p tcp -m tcp --dport 22 -j ACCEPT\n"
            )

    def run_firewall(self, operation, *, forwarding="0\n0\n0", routed="disabled",
                     expected=0, **flags):
        result = subprocess.run(
            ["/bin/sh", self.script, operation, "closed"],
            env=dict(self.env, GTOG_TEST_FORWARDING=forwarding, GTOG_TEST_ROUTED=routed, **flags),
            text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result

    def test_cold_boot_then_docker_reuses_jump(self):
        self.run_firewall("apply")
        for family in FAMILIES:
            state = self.root / family
            rules = state.read_text().splitlines()
            self.assertEqual(rules.count("-N DOCKER-USER"), 1)
            self.assertEqual(rules.count(GUARD_JUMP), 1)
            self.assertEqual(rules.count(FORWARD_JUMP), 1)
            self.assertLess(rules.index(FORWARD_JUMP), rules.index("-A FORWARD -j THIRD-PARTY"))
            # Docker reutiliza DOCKER-USER y reinstala su salto de FORWARD.
            rules.insert(3, "-N DOCKER-FORWARD")
            rules.remove(FORWARD_JUMP)
            index = rules.index("-A FORWARD -j THIRD-PARTY")
            rules[index:index] = [FORWARD_JUMP, "-A FORWARD -j DOCKER-FORWARD"]
            state.write_text("\n".join(rules) + "\n")
        self.run_firewall("verify", forwarding="1\n0\n0", routed="deny")
        self.run_firewall("apply", forwarding="1\n0\n0", routed="deny")
        for family in FAMILIES:
            transactions = (self.root / f"{family}.transactions").read_text()
            self.assertEqual(transactions.count("COMMIT"), 1)

    def test_nf_tables_rendering_and_wrong_rule_order(self):
        self.run_firewall("apply")
        state = self.root / "ip6tables"
        output = state.read_text().replace("RELATED,ESTABLISHED", "ESTABLISHED,RELATED")
        state.write_text(output)
        self.run_firewall("verify")
        lines = output.splitlines()
        lines.remove(GUARD_JUMP)
        lines.extend(["-A DOCKER-USER -j RETURN", GUARD_JUMP])
        state.write_text("\n".join(lines) + "\n")
        result = self.run_firewall("verify", expected=1)
        self.assertIn("fuera de orden", result.stderr)

    def test_forwarding_must_agree_with_routed(self):
        for forwarding, routed in (("1\n0\n0", "disabled"), ("0\n1\n0", "disabled"),
                                   ("0\n0\n1", "disabled"), ("0\n0\n0", "deny"),
                                   ("1\n0\n0", "allow"), ("x\n0\n0", "disabled")):
            with self.subTest(forwarding=forwarding, routed=routed):
                self.run_firewall("apply", forwarding=forwarding, routed=routed, expected=1)
        self.run_firewall("apply", expected=1, GTOG_TEST_FAIL_SYSCTL="1")
        self.assertFalse(any(self.root.glob("*.transactions")))
        self.run_firewall("apply", forwarding="0\n1\n0", routed="deny")

    def test_disabled_does_not_hide_permissive_ufw_configuration(self):
        self.defaults.write_text(UFW_DEFAULTS.replace('FORWARD_POLICY="DROP"', 'FORWARD_POLICY="ACCEPT"'))
        result = self.run_firewall("apply", expected=1)
        self.assertIn("DEFAULT_FORWARD_POLICY", result.stderr)
        self.assertFalse(any(self.root.glob("*.transactions")))

    def test_inactive_ufw_and_permissive_kernel_policy_are_rejected(self):
        self.env["GTOG_TEST_UFW"] = "inactive"
        self.run_firewall("apply", expected=1)
        self.assertFalse(any(self.root.glob("*.transactions")))
        self.env["GTOG_TEST_UFW"] = "active"
        state = self.root / "ip6tables"
        state.write_text(state.read_text().replace("-P FORWARD DROP", "-P FORWARD ACCEPT"))
        result = self.run_firewall("apply", expected=1)
        self.assertIn("ip6tables: se requiere política DROP en FORWARD", result.stderr)
        self.assertNotIn(GUARD_JUMP, state.read_text())

    def test_extra_ipv6_input_authorization_is_rejected(self):
        state = self.root / "ip6tables"
        state.write_text(state.read_text() + "-A ufw6-user-input -p tcp -m tcp --dport 443 -j ACCEPT\n")
        result = self.run_firewall("apply", expected=1)
        self.assertIn("ip6tables: las autorizaciones de entrada", result.stderr)
        self.assertNotIn(GUARD_JUMP, state.read_text())

    def test_partial_transaction_failure_preserves_working_family(self):
        self.run_firewall("apply", expected=1, GTOG_TEST_FAIL_RESTORE="ip6tables")
        self.assertIn(GUARD_JUMP, (self.root / "iptables").read_text())
        self.assertNotIn(GUARD_JUMP, (self.root / "ip6tables").read_text())
        self.run_firewall("apply")
        self.run_firewall("verify")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--mock"]:
        sys.exit(mock_command(sys.argv[2], sys.argv[3:]))
    unittest.main()
