import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from system import linux


class FakeRunner:
    """记录调用并返回预设结果的替身执行器"""

    def __init__(self, ok=None):
        self.ok = ok or (lambda argv: True)
        self.calls = []

    def __call__(self, argv, blocking):
        self.calls.append((tuple(argv), blocking))
        return self.ok(argv)


def which_available(*commands):
    available = set(commands)
    return lambda cmd: cmd in available


class NoNoctaliaTestCase(unittest.TestCase):
    """默认关闭 Noctalia 探测，保证测试不受宿主环境影响"""

    def setUp(self):
        patcher = mock.patch.object(
            linux, "_noctalia_running", return_value=False
        )
        patcher.start()
        self.addCleanup(patcher.stop)


class SessionDetectionTest(unittest.TestCase):
    def test_detects_desktop_variants(self):
        env = {
            "XDG_CURRENT_DESKTOP": "ubuntu:GNOME",
            "XDG_SESSION_DESKTOP": "gnome",
            "DESKTOP_SESSION": "ubuntu",
        }
        self.assertEqual(linux._session_ids(env), {"ubuntu", "gnome"})

    def test_detects_compositor_socket_env(self):
        ids = linux._session_ids({
            "SWAYSOCK": "/run/user/1000/sway-ipc.sock",
            "HYPRLAND_INSTANCE_SIGNATURE": "abc",
            "NIRI_SOCKET": "/run/user/1000/niri.sock",
            "I3SOCK": "/tmp/i3.sock",
        })
        self.assertTrue({"sway", "hyprland", "niri", "i3"} <= ids)


class LockCandidatesTest(NoNoctaliaTestCase):
    def first(self, env):
        return linux._candidates_for("lock", env)[0]

    def test_gnome_uses_dbus_lock(self):
        env = {"XDG_CURRENT_DESKTOP": "GNOME", "XDG_SESSION_TYPE": "wayland"}
        argv, blocking = self.first(env)
        self.assertEqual(argv[:2], ("gdbus", "call"))
        self.assertIn("org.gnome.ScreenSaver.Lock", argv)
        self.assertFalse(blocking)

    def test_kde_tries_qdbus_variants(self):
        env = {"XDG_CURRENT_DESKTOP": "KDE"}
        candidates = linux._candidates_for("lock", env)
        names = [argv[0] for argv, _ in candidates[:3]]
        self.assertEqual(names, ["qdbus6", "qdbus", "qdbus-qt6"])

    def test_wm_specific_lockers_first(self):
        cases = {
            "i3": ("i3lock",),
            "sway": ("swaylock",),
            "Hyprland": ("hyprlock",),
            "niri": ("swaylock",),
        }
        for desktop, expected in cases.items():
            with self.subTest(desktop=desktop):
                env = {"XDG_CURRENT_DESKTOP": desktop, "WAYLAND_DISPLAY": "wayland-1"}
                argv, blocking = self.first(env)
                self.assertEqual(argv, expected)
                self.assertTrue(blocking)

    def test_unknown_wayland_prefers_wayland_locker(self):
        argv, blocking = self.first({"WAYLAND_DISPLAY": "wayland-1"})
        self.assertEqual(argv, ("swaylock",))
        self.assertTrue(blocking)

    def test_unknown_x11_prefers_x11_locker(self):
        argv, blocking = self.first({"XDG_SESSION_TYPE": "x11"})
        self.assertEqual(argv, ("i3lock",))
        self.assertTrue(blocking)

    def test_loginctl_is_deduplicated(self):
        candidates = linux._candidates_for(
            "lock", {"XDG_CURRENT_DESKTOP": "GNOME"}
        )
        argv_list = [argv for argv, _ in candidates]
        self.assertEqual(argv_list.count(("loginctl", "lock-session")), 1)

    def test_execute_falls_back_when_command_fails(self):
        env = {"XDG_CURRENT_DESKTOP": "i3"}
        which = which_available("i3lock", "loginctl")
        runner = FakeRunner(lambda argv: argv[0] == "loginctl")
        result = linux.execute("lock", env=env, which=which, runner=runner)
        self.assertTrue(result)
        self.assertEqual(
            [argv for argv, _ in runner.calls],
            [("i3lock",), ("loginctl", "lock-session")],
        )
        self.assertTrue(runner.calls[0][1])

    def test_execute_reports_when_no_method_available(self):
        stderr = io.StringIO()
        runner = FakeRunner()
        with redirect_stderr(stderr):
            result = linux.execute(
                "lock",
                env={},
                which=lambda cmd: False,
                runner=runner,
            )
        self.assertFalse(result)
        self.assertEqual(runner.calls, [])
        self.assertIn("no available method", stderr.getvalue())

    def test_execute_reports_when_all_methods_fail(self):
        stderr = io.StringIO()
        runner = FakeRunner(lambda argv: False)
        with redirect_stderr(stderr):
            result = linux.execute(
                "lock",
                env={"XDG_SESSION_TYPE": "x11"},
                which=which_available("i3lock", "loginctl"),
                runner=runner,
            )
        self.assertFalse(result)
        self.assertIn("failed to execute 'lock'", stderr.getvalue())


class PowerCandidatesTest(NoNoctaliaTestCase):
    def test_suspend_tries_systemd_then_logind(self):
        candidates = linux._candidates_for("suspend", {})
        commands = [argv for argv, _ in candidates]
        self.assertEqual(commands[0], ("systemctl", "--no-block", "suspend"))
        self.assertIn(("loginctl", "suspend"), commands)

    def test_shutdown_and_reboot(self):
        shutdown = [argv for argv, _ in linux._candidates_for("shutdown", {})]
        reboot = [argv for argv, _ in linux._candidates_for("reboot", {})]
        self.assertIn(("systemctl", "--no-block", "poweroff"), shutdown)
        self.assertIn(("shutdown", "-h", "now"), shutdown)
        self.assertIn(("systemctl", "--no-block", "reboot"), reboot)
        self.assertIn(("shutdown", "-r", "now"), reboot)

    def test_unknown_action_raises(self):
        with self.assertRaises(ValueError):
            linux._candidates_for("unknown", {})


class LogoutCandidatesTest(NoNoctaliaTestCase):
    def test_window_manager_logout_commands(self):
        cases = {
            "i3": ("i3-msg", "exit"),
            "sway": ("swaymsg", "exit"),
            "Hyprland": ("hyprctl", "dispatch", "exit"),
            "niri": ("niri", "msg", "action", "quit", "--skip-confirmation"),
        }
        for desktop, expected in cases.items():
            with self.subTest(desktop=desktop):
                candidates = linux._candidates_for(
                    "logout", {"XDG_CURRENT_DESKTOP": desktop}
                )
                self.assertEqual(candidates[0][0], expected)

    def test_logout_prefers_current_session_over_all_user_sessions(self):
        env = {
            "XDG_CURRENT_DESKTOP": "sway",
            "XDG_SESSION_ID": "42",
            "USER": "alice",
        }
        commands = [
            argv for argv, _ in linux._candidates_for("logout", env)
        ]
        self.assertIn(("loginctl", "terminate-session", "42"), commands)
        self.assertIn(("loginctl", "terminate-user", "alice"), commands)
        self.assertLess(
            commands.index(("loginctl", "terminate-session", "42")),
            commands.index(("loginctl", "terminate-user", "alice")),
        )


class NoctaliaTest(unittest.TestCase):
    def _write_settings(self, root, lock_on_suspend):
        config_dir = Path(root) / "noctalia"
        config_dir.mkdir()
        (config_dir / "settings.json").write_text(
            json.dumps({"general": {"lockOnSuspend": lock_on_suspend}}),
            encoding="utf-8",
        )
        return {"XDG_CONFIG_HOME": root}

    def test_detects_running_noctalia_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            pid_dir = Path(tmp) / "1234"
            pid_dir.mkdir()
            (pid_dir / "cmdline").write_bytes(
                b"qs\0-c\0noctalia-shell\0"
            )
            self.assertTrue(linux._noctalia_running(tmp))

    def test_ignores_other_quickshell_configs(self):
        with tempfile.TemporaryDirectory() as tmp:
            pid_dir = Path(tmp) / "1234"
            pid_dir.mkdir()
            (pid_dir / "cmdline").write_bytes(
                b"qs\0-c\0other-shell\0"
            )
            self.assertFalse(linux._noctalia_running(tmp))

    def test_detects_path_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            pid_dir = Path(tmp) / "1234"
            pid_dir.mkdir()
            (pid_dir / "cmdline").write_bytes(
                b"/usr/bin/quickshell\0-p\0/etc/xdg/quickshell/noctalia-shell\0"
            )
            self.assertTrue(linux._noctalia_running(tmp))

    def test_lock_prefers_noctalia_ipc(self):
        with mock.patch.object(
            linux, "_noctalia_running", return_value=True
        ):
            argv, blocking = linux._candidates_for(
                "lock", {"XDG_CURRENT_DESKTOP": "niri"}
            )[0]
        self.assertEqual(
            argv,
            (
                "qs", "-c", "noctalia-shell", "ipc", "call",
                "lockScreen", "lock",
            ),
        )
        self.assertFalse(blocking)

    def test_execute_uses_noctalia_lock(self):
        runner = FakeRunner()
        with mock.patch.object(
            linux, "_noctalia_running", return_value=True
        ):
            result = linux.execute(
                "lock",
                env={"XDG_CURRENT_DESKTOP": "niri"},
                which=which_available(
                    "qs", "quickshell", "swaylock", "loginctl"
                ),
                runner=runner,
            )
        self.assertTrue(result)
        self.assertEqual(
            runner.calls[0][0],
            (
                "qs", "-c", "noctalia-shell", "ipc", "call",
                "lockScreen", "lock",
            ),
        )

    def test_suspend_uses_noctalia_lock_and_suspend_when_enabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = self._write_settings(tmp, True)
            with mock.patch.object(
                linux, "_noctalia_running", return_value=True
            ):
                candidates = linux._candidates_for("suspend", env)
        self.assertEqual(
            candidates[0][0],
            (
                "qs", "-c", "noctalia-shell", "ipc", "call",
                "sessionMenu", "lockAndSuspend",
            ),
        )

    def test_suspend_skips_noctalia_when_lock_on_suspend_disabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = self._write_settings(tmp, False)
            with mock.patch.object(
                linux, "_noctalia_running", return_value=True
            ):
                candidates = linux._candidates_for("suspend", env)
        self.assertEqual(
            candidates[0][0],
            ("systemctl", "--no-block", "suspend"),
        )


if __name__ == "__main__":
    unittest.main()
