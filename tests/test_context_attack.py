"""Tests for src/attacks/context_attack.py and experiments/08_context_decomposition.py (E017)."""

import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import torch

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from attacks import context_attack as ca  # noqa: E402
from data.ctu13 import Ctu13Preprocessor  # noqa: E402


def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / "experiments" / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def synthetic_frame(n, rng):
    pkts = rng.integers(1, 40, n).astype(float)
    src = pkts * rng.integers(60, 500, n)
    tot = src + rng.integers(0, 3000, n)
    return pd.DataFrame({
        "Dur": rng.random(n) * 30, "TotPkts": pkts, "TotBytes": tot, "SrcBytes": src,
        "sTos": rng.integers(0, 2, n).astype(float), "dTos": np.zeros(n),
        "Proto": rng.choice(["tcp", "udp", "icmp"], n), "Dir": rng.choice(["->", "<->"], n),
        "State": rng.choice(["S_RA", "SR_SA", "CON", "INT"], n), "Label": np.zeros(n, dtype=np.int64),
    })


def make_chunk(rng, n=400, window=100, n_bot_hosts=3):
    df = synthetic_frame(n, rng)
    pre = Ctu13Preprocessor()
    X, _ = pre.preprocess(df, fit=True)
    y = np.zeros(n, dtype=np.int64)
    y[rng.random(n) < 0.3] = 1
    src = np.where(y == 1, rng.integers(0, n_bot_hosts, n), rng.integers(100, 140, n)).astype(np.int64)
    dst = rng.integers(200, 230, n).astype(np.int64)
    raw = df[["Dur", "TotPkts", "TotBytes", "SrcBytes"]].to_numpy(dtype=np.float64)
    chunk = ca.Chunk(X, raw, y, src, dst, np.arange(n) // window)
    mean = torch.as_tensor(pre.scaler.mean_, dtype=torch.float64)
    scale = torch.as_tensor(pre.scaler.scale_, dtype=torch.float64)
    return chunk, df, pre, mean, scale


class TestFeatures(unittest.TestCase):
    def test_volume_features_match_preprocessor(self):
        chunk, df, pre, mean, scale = make_chunk(np.random.default_rng(0))
        raw = torch.as_tensor(chunk.raw)
        vol = ca.volume_features(raw[:, 0], raw[:, 1], raw[:, 2], raw[:, 3], mean, scale)
        np.testing.assert_allclose(vol.numpy(), chunk.X[:, :ca.N_VOLUME], atol=1e-5)
        self.assertEqual(pre.feature_names[:ca.N_VOLUME],
                         ["log_Dur", "log_TotPkts", "log_TotBytes", "log_SrcBytes", "log_DstBytes", "log_BytesPerPkt"])

    def test_host_context_matches_numpy(self):
        tab = load("tabular_baselines", "00_tabular_baselines.py")
        chunk, *_ = make_chunk(np.random.default_rng(1))
        ref = np.vstack([tab.host_context(chunk.X[a:a + 100], chunk.src_key[a:a + 100], chunk.dst_key[a:a + 100], 100)
                         for a in range(0, 400, 100)])
        ctx = ca.make_context(chunk.src_key, chunk.dst_key, chunk.win, "cpu")
        np.testing.assert_allclose(ca.host_context_t(torch.as_tensor(chunk.X), ctx).numpy(), ref, atol=1e-5)

    def test_graph_nodes_do_not_cross_windows(self):
        ctx = ca.make_context(np.array([1, 1]), np.array([2, 2]), np.array([0, 1]), "cpu")
        self.assertEqual(ctx.n_nodes, 4)
        self.assertNotEqual(int(ctx.edge_src[0]), int(ctx.edge_src[1]))


class TestProjection(unittest.TestCase):
    def test_shaping_feasible(self):
        rng = np.random.default_rng(2)
        n = 50
        raw = torch.as_tensor(np.stack([rng.random(n) * 10, rng.integers(1, 20, n), rng.integers(500, 9000, n), rng.integers(100, 4000, n)], 1).astype(float))
        g = torch.as_tensor(rng.integers(0, 5, n))
        budget = torch.full((5,), 3000.0, dtype=torch.float64)
        dsrc, dpkts, ddur = ca.project_shaping(torch.rand(n, dtype=torch.float64) * 9e4, torch.rand(n, dtype=torch.float64) * 900,
                                               torch.rand(n, dtype=torch.float64) * 99, raw, g, budget)
        dsrc, dpkts, ddur = ca.integerize_shaping(dsrc, dpkts, ddur, raw)
        spent = torch.zeros(5, dtype=torch.float64).index_add_(0, g, dsrc)
        self.assertTrue((spent <= budget).all())
        self.assertTrue((dsrc >= 0).all() and (dpkts >= 0).all() and (ddur >= 0).all())
        self.assertTrue((dpkts * ca.MIN_PKT_BYTES <= dsrc).all())
        self.assertTrue((ddur <= raw[:, 0]).all())

    def test_no_delay_without_shaping_budget(self):
        raw = torch.tensor([[5.0, 3.0, 1000.0, 500.0]], dtype=torch.float64)
        _, _, ddur = ca.project_shaping(torch.ones(1, dtype=torch.float64), torch.ones(1, dtype=torch.float64),
                                        torch.full((1,), 4.0, dtype=torch.float64), raw, torch.zeros(1, dtype=torch.long),
                                        torch.zeros(1, dtype=torch.float64))
        self.assertEqual(float(ddur), 0.0)

    def test_decoys_within_budget(self):
        n = 30
        dst = torch.full((n,), 200.0, dtype=torch.float64)
        g = torch.as_tensor(np.arange(n) % 3)
        budget = torch.full((3,), 5000.0, dtype=torch.float64)
        dur, pkts, src = ca.project_decoys(torch.rand(n, dtype=torch.float64), torch.full((n,), 5.0, dtype=torch.float64),
                                           torch.full((n,), 900.0, dtype=torch.float64), dst, torch.ones(n, dtype=torch.float64), g, budget)
        dur, pkts, src = ca.integerize_decoys(dur, pkts, src, dst)
        cost = torch.zeros(3, dtype=torch.float64).index_add_(0, g, src + dst)
        self.assertTrue((cost <= budget).all())
        self.assertTrue((pkts >= 1).all() and (src >= ca.DECOY_MIN_SRC).all())


class TestPlanAndAttack(unittest.TestCase):
    def setUp(self):
        self.chunk, _, _, self.mean, self.scale = make_chunk(np.random.default_rng(3))

    def test_plan_budgets_and_split(self):
        rng = np.random.default_rng(0)
        a = ca.build_plan(self.chunk, 0.5, 0.0, rng)
        b = ca.build_plan(self.chunk, 0.5, 1.0, rng)
        c = ca.build_plan(self.chunk, 0.5, 0.5, rng)
        self.assertEqual(len(a.dec_group), 0)
        self.assertTrue((b.budget_shape == 0).all())
        np.testing.assert_allclose(c.budget_shape + c.budget_decoy, 0.5 * c.base_bytes)
        self.assertGreater(len(b.dec_group), 0)
        # decoys come from bot hosts to destinations seen in the same window
        self.assertTrue(np.isin(b.dec_src_key, self.chunk.src_key[self.chunk.y == 1]).all())
        zero = ca.build_plan(self.chunk, 0.0, 0.0, rng)
        self.assertEqual(len(zero.dec_group), 0)

    def test_shaping_lowers_logit_within_budget(self):
        rng = np.random.default_rng(0)
        plan = ca.build_plan(self.chunk, 0.5, 0.0, rng)
        fn = lambda X, ctx: -X[:, 3]  # noqa: E731  low logit = more SrcBytes
        clean = ca.run_attack(self.chunk, ca.build_plan(self.chunk, 0.0, 0.0, rng), fn, 0.0, self.mean, self.scale, rng, "cpu", steps=5)
        res = ca.run_attack(self.chunk, plan, fn, 0.0, self.mean, self.scale, rng, "cpu", steps=10)
        bots = self.chunk.y == 1
        np.testing.assert_allclose(clean["X"].numpy(), self.chunk.X, atol=1e-5)  # beta=0 leaves flows unchanged
        self.assertLess(float(fn(res["X"], res["ctx"])[:len(bots)][bots].mean()), float(fn(clean["X"], clean["ctx"])[bots].mean()))
        self.assertTrue((res["group_shape"].numpy() <= plan.budget_shape + 1e-6).all())
        np.testing.assert_allclose(res["X"].numpy()[~bots], self.chunk.X[~bots])

    def test_injection_cannot_move_context_free_model(self):
        rng = np.random.default_rng(0)
        plan = ca.build_plan(self.chunk, 0.5, 1.0, rng)
        fn = lambda X, ctx: X[:, :6].sum(1)  # noqa: E731  ignores context
        res = ca.run_attack(self.chunk, plan, fn, 0.0, self.mean, self.scale, rng, "cpu", steps=5)
        self.assertGreater(res["m"], 0)
        np.testing.assert_allclose(res["X"].numpy()[:len(self.chunk.y)], self.chunk.X, atol=1e-5)
        self.assertTrue((res["group_decoy"].numpy() <= plan.budget_decoy + 1e-6).all())

    def test_injection_moves_context_model(self):
        rng = np.random.default_rng(0)
        plan = ca.build_plan(self.chunk, 0.5, 1.0, rng)

        def fn(X, ctx):
            return ca.host_context_t(X, ctx)[:, 36:42].sum(1)  # source-host mean volume

        res = ca.run_attack(self.chunk, plan, fn, 0.0, self.mean, self.scale, rng, "cpu", steps=8)
        clean = ca.run_attack(self.chunk, ca.build_plan(self.chunk, 0.0, 0.0, rng), fn, 0.0, self.mean, self.scale, rng, "cpu", steps=1)
        bots = self.chunk.y == 1
        self.assertLess(float(fn(res["X"], res["ctx"])[:len(bots)][bots].mean()), float(fn(clean["X"], clean["ctx"])[bots].mean()))


class TestSummary(unittest.TestCase):
    def test_g_and_s(self):
        m = load("context_decomposition", "08_context_decomposition.py")
        grid = m.condition_grid([0.1], [0.0, 0.5, 1.0], True)
        self.assertIn((0.05, 0.0), grid)
        self.assertIn((0.05, 1.0), grid)
        recall = {(0.0, 0.0): 0.9, (0.1, 0.0): 0.8, (0.1, 1.0): 0.9, (0.1, 0.5): 0.7, (0.05, 0.0): 0.85, (0.05, 1.0): 0.9}
        cond = lambda b, r: "clean" if b == 0 else "A" if r == 0 else "B" if r == 1 else "C"  # noqa: E731
        rows = pd.DataFrame([{"detector": "d", "origin": "white", "attack_seed": 0, "delay": "free", "beta": b, "rho": r,
                              "condition": cond(b, r), "recall": v} for (b, r), v in recall.items()]
                            + [{"detector": "d", "origin": "white", "attack_seed": 0, "delay": "free", "beta": 0.0, "rho": 0.0,
                                "condition": "D", "recall": 0.1}])  # delay-only row must not disturb the clean baseline
        out = m.summarize(rows, [0.0, 0.5, 1.0]).iloc[0]
        self.assertAlmostEqual(out.delta_A, 0.1)
        self.assertAlmostEqual(out.delta_B, 0.0)
        self.assertAlmostEqual(out.delta_Cstar, 0.2)
        self.assertAlmostEqual(out.G, 0.1)
        self.assertAlmostEqual(out.S_max_abs, 0.2 - 0.05 - 0.0)


class TestDelayAndRestarts(unittest.TestCase):
    def setUp(self):
        self.chunk, _, _, self.mean, self.scale = make_chunk(np.random.default_rng(4))
        self.fn = lambda X, ctx: -X[:, 0]  # noqa: E731  lower logit = longer Dur
        self.bots = self.chunk.y == 1

    def dur_gain(self, beta, rho, delay):
        rng = np.random.default_rng(0)
        plan = ca.build_plan(self.chunk, beta, rho, rng)
        res = ca.run_attack(self.chunk, plan, self.fn, 0.0, self.mean, self.scale, rng, "cpu", steps=5, delay=delay)
        return float((res["X"][:len(self.bots)][torch.as_tensor(self.bots), 0] - torch.as_tensor(self.chunk.X[self.bots, 0])).mean())

    def test_delay_modes(self):
        self.assertGreater(self.dur_gain(0.0, 0.0, "free"), 0.0)      # delay-only attacker, no bytes
        self.assertGreater(self.dur_gain(0.5, 1.0, "free"), 0.0)      # B keeps free delay
        self.assertEqual(self.dur_gain(0.5, 1.0, "coupled"), 0.0)     # pilot behaviour: no shaping share, no delay
        self.assertEqual(self.dur_gain(0.5, 0.0, "off"), 0.0)         # bytes only
        self.assertGreater(self.dur_gain(0.5, 0.0, "coupled"), 0.0)
        with self.assertRaises(ValueError):
            self.dur_gain(0.5, 0.0, "bogus")

    def test_restarts_not_worse(self):
        fn = lambda X, ctx: -X[:, 3]  # noqa: E731
        plan = ca.build_plan(self.chunk, 0.5, 0.0, np.random.default_rng(0))
        bot = torch.as_tensor(plan.bot)

        def loss(restarts):
            res = ca.run_attack(self.chunk, plan, fn, 0.0, self.mean, self.scale, np.random.default_rng(1), "cpu",
                                steps=3, restarts=restarts)
            return float(torch.nn.functional.softplus(fn(res["X"], res["ctx"])[bot]).mean())

        self.assertLessEqual(loss(4), loss(1) + 1e-9)


class TestHostWindow(unittest.TestCase):
    def test_tally_host_window(self):
        m = load("context_decomposition", "08_context_decomposition.py")
        chunk, *_ = make_chunk(np.random.default_rng(5))
        plan = ca.build_plan(chunk, 0.5, 1.0, np.random.default_rng(0))

        class Det:  # alarms on every original botnet flow, silent on decoys
            def score(self, X, ctx):
                s = torch.zeros(X.shape[0])
                s[:len(chunk.y)][torch.as_tensor(chunk.y == 1)] = 1.0
                return s.numpy()

        res = {"X": torch.zeros(len(chunk.y) + len(plan.dec_group), 36), "ctx": None, "n": len(chunk.y), "m": len(plan.dec_group)}
        c = m.tally(Det(), 0.5, chunk, res, plan)
        self.assertEqual(c["hw_own"], c["hw_groups"])
        self.assertEqual(c["tp1"], int((chunk.y == 1).sum()))
        met = m.metrics(c)
        self.assertEqual(met["hostwin_recall"], 1.0)
        self.assertEqual(met["decoy_alarm_rate"], 0.0)


class TestNetflowSpace(unittest.TestCase):
    """E024: NetFlow-v3 feature space (raw -> driven columns)."""

    def setUp(self):
        from data.netflow_v3 import NetFlowV3Preprocessor
        sys.path.insert(0, str(Path(__file__).parent))
        from test_netflow_v3 import make_netflow_frame
        rng = np.random.default_rng(5)
        df = make_netflow_frame(600, seed=5)
        for c in ("IN_BYTES", "OUT_BYTES", "IN_PKTS", "OUT_PKTS", "FLOW_DURATION_MILLISECONDS", "DURATION_IN"):
            df[c] = df[c].abs() + 100.0
        pre = NetFlowV3Preprocessor()
        X, _ = pre.preprocess(df, fit=True)
        self.names, self.pre, self.X = pre.feature_names, pre, X
        clean = np.expm1(pre.transform_raw(df, fit=False))
        col = lambda c: clean[:, self.names.index(c)]  # noqa: E731
        self.raw = np.stack([col("FLOW_DURATION_MILLISECONDS"), col("IN_PKTS") + col("OUT_PKTS"),
                             col("IN_BYTES") + col("OUT_BYTES"), col("IN_BYTES")], axis=1)
        self.aux = np.stack([col(c) for c in ca.NETFLOW_AUX_COLUMNS], axis=1)
        self.mean = torch.as_tensor(pre.scaler.mean_, dtype=torch.float64)
        self.scale = torch.as_tensor(pre.scaler.scale_, dtype=torch.float64)
        y = (rng.random(600) < 0.3).astype(np.int64)
        src = np.where(y == 1, rng.integers(0, 3, 600), rng.integers(100, 140, 600)).astype(np.int64)
        dst = rng.integers(200, 230, 600).astype(np.int64)
        self.chunk = ca.Chunk(X, self.raw, y, src, dst, np.arange(600) // 100, self.aux)
        self.space = ca.netflow_space(self.names)

    def test_identity_reproduces_clean_columns(self):
        r = torch.as_tensor(self.raw)
        vol = self.space.volume(*r.unbind(1), r.unbind(1), torch.as_tensor(self.aux), self.mean, self.scale)
        np.testing.assert_allclose(vol.numpy(), self.X[:, self.space.vol_idx], atol=2e-5)

    def test_attack_changes_only_driven_columns_of_bot_flows(self):
        rng = np.random.default_rng(0)
        plan = ca.build_plan(self.chunk, 0.5, 0.5, rng)
        self.assertEqual(plan.dec_cat.shape[1], self.X.shape[1])
        fn = lambda X, ctx: -X[:, int(self.space.vol_idx[0])]  # noqa: E731  more IN_BYTES = lower logit
        res = ca.run_attack(self.chunk, plan, fn, 0.0, self.mean, self.scale, rng, "cpu", steps=8, delay="off", space=self.space)
        X = res["X"].numpy()
        self.assertEqual(X.shape, (len(self.chunk.y) + res["m"], self.X.shape[1]))
        other = np.setdiff1d(np.arange(self.X.shape[1]), self.space.vol_idx)
        np.testing.assert_allclose(X[: len(self.chunk.y)][:, other], self.X[:, other], atol=1e-6)
        benign = self.chunk.y == 0
        np.testing.assert_allclose(X[: len(self.chunk.y)][benign], self.X[benign], atol=1e-6)
        self.assertGreater(res["cost_shape"], 0.0)
        for g, b in ((res["group_shape"], plan.budget_shape), (res["group_decoy"], plan.budget_decoy)):
            if g is not None:
                self.assertTrue((g.numpy() <= b + 1e-6).all())


if __name__ == "__main__":
    unittest.main()


class TestEnsembleDetector(unittest.TestCase):
    """E031: mean-logit ensemble of GNN members."""

    def setUp(self):
        self.m = load("context_decomposition", "08_context_decomposition.py")

        class Member:
            def __init__(self, w):
                self.w = torch.nn.Parameter(torch.tensor(w))

            def logit(self, X, ctx):
                return X[:, 0] * self.w

        self.Member = Member
        self.X = torch.randn(7, 3, dtype=torch.float64)

    def test_single_member_equals_member(self):
        a = self.Member(1.5)
        ens = self.m.EnsembleGNNDetector("e", [a])
        self.assertTrue(torch.allclose(ens.logit(self.X, None), a.logit(self.X, None)))
        np.testing.assert_allclose(ens.score(self.X, None), torch.sigmoid(a.logit(self.X, None)).detach().numpy())

    def test_mean_and_gradient(self):
        a, b = self.Member(1.0), self.Member(-3.0)
        ens = self.m.EnsembleGNNDetector("e", [a, b])
        X = self.X.clone().requires_grad_(True)
        z = ens.logit(X, None)
        self.assertTrue(torch.allclose(z, X[:, 0] * -1.0))
        z.sum().backward()
        self.assertTrue(torch.allclose(X.grad[:, 0], torch.full((7,), -1.0, dtype=torch.float64)))
        self.assertIsNotNone(a.w.grad); self.assertIsNotNone(b.w.grad)

    def test_checkpointing_matches_plain_gradient(self):
        class NonLinear(self.Member):
            def logit(self, X, ctx):
                return torch.tanh(X[:, 0] * self.w) * X[:, 1]

        members = [NonLinear(w) for w in (0.7, -1.3, 2.1)]
        ens = self.m.EnsembleGNNDetector("e", members)
        X1 = self.X.clone().requires_grad_(True)
        X2 = self.X.clone().requires_grad_(True)
        z1 = ens.logit(X1, None)
        z2 = torch.stack([m.logit(X2, None) for m in members]).mean(0)
        self.assertTrue(torch.equal(z1, z2))
        g1, = torch.autograd.grad(z1.pow(2).sum(), X1)
        g2, = torch.autograd.grad(z2.pow(2).sum(), X2)
        self.assertTrue(torch.allclose(g1, g2))

    def test_args(self):
        args = self.m.parse_args(["--ensemble-checkpoints", "a.pt", "b.pt", "--families", "gnn"])
        self.assertEqual(len(args.ensemble_checkpoints), 2)
        self.assertIsNone(args.gnn_checkpoint)
        self.assertEqual(args.families, ["gnn"])
