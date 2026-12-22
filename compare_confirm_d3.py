"""D3 doğrulama: aday (lr 4e-5) genel model - referans genel model, YENİ test bölmesinde, TEK SEFER. Plan: config.yaml `confirm_d3`.
Kapı: `confirm_d3.approved_by_user` dolu VE TEST_APPROVED_CONFIRM_D3 = o metnin ilk 10 karakteri. Çıktı varsa çalışmaz. Metin yazdırılmaz.
"""
import json
import os
import time

os.environ["EXPERIMENT"] = "d3"
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402

from compare_d3 import boot, enc, load_ft  # noqa: E402
from evaluate import build_pool, load_config, load_distractors, load_model, rank_metrics, summarize  # noqa: E402


def main():
    cfg = load_config()
    cc = cfg["confirm_d3"]
    ap = cc.get("approved_by_user")
    if not ap or os.environ.get("TEST_APPROVED_CONFIRM_D3") != str(ap)[:10]:
        raise SystemExit("Doğrulama testi için kullanıcı onayı yok (config confirm_d3.approved_by_user + TEST_APPROVED_CONFIRM_D3): test AÇILMAZ")
    out_path = f"{cfg['eval']['results_dir']}/{cc['out_file']}"
    assert not os.path.exists(out_path), f"{out_path} zaten var: test ikinci kez açılmaz"
    names = {kind: {s: cc[f"{kind}_model"].format(seed=s) for s in cc["seeds"]} for kind in ("reference", "candidate")}
    for d in names.values():
        for m in d.values():
            assert os.path.isdir(f"{cfg['paths']['models_dir']}/{m}/best"), f"model yok: {m}"

    t0 = time.time()
    torch.manual_seed(cfg["seed"]); np.random.seed(cfg["seed"])
    cfg["paths"]["processed_dir"] = cc["processed_dir"]
    cfg["distractors"]["n_per_split"] = cc["distractors"]["n"]
    cfg["distractors"]["hash_file"] = "distractors_report.json"
    df = pd.read_parquet(f"{cc['processed_dir']}/test.parquet")
    dist, dhash = load_distractors(cfg, "test")
    assert len(df) == cc["n_test_per_topic"] * len(cc["topics"]), "test boyutu ön kayıtla uyuşmuyor"
    passages, pos_idx = build_pool(df, dist)
    assert len(passages) == len(df) + len(dist), "havuzda çakışan pasaj var"
    queries, topic = df.query_text.tolist(), df.topic.to_numpy()
    K = cfg["eval"]["k"]

    def measure(model):
        return rank_metrics(enc(model, queries, True) @ enc(model, passages).T, pos_idx, K)

    M = {"baseline": measure(load_model(cfg))}
    per_seed = {}
    for kind, d in names.items():
        for s, name in d.items():
            per_seed.setdefault(kind, {})[s] = measure(load_ft(name))
            print(f"{name} bitti ({time.time() - t0:.0f} sn)", flush=True)
        M[kind] = {k: np.mean([per_seed[kind][s][k] for s in cc["seeds"]], axis=0) for k in M["baseline"]}

    b = cc["bootstrap"]
    pair = lambda a, c, mask=slice(None): boot(M[a]["ndcg"][mask], M[c]["ndcg"][mask], b["n"], b["seed"], b["ci"])
    primary = pair("candidate", "reference")
    primary["karar"] = ("kazanç doğrulandı" if primary["ci_alt"] > 0 else
                        "aday daha kötü" if primary["ci_ust"] < 0 else "doğrulanamadı")
    primary["etki_marjdan_kucuk"] = bool(primary["ci_alt"] >= -cc["practical_margin_ndcg"] and primary["ci_ust"] <= cc["practical_margin_ndcg"])
    primary["tohum_basina_fark"] = {str(s): float((per_seed["candidate"][s]["ndcg"] - per_seed["reference"][s]["ndcg"]).mean()) for s in cc["seeds"]}
    primary["konu"] = {t: pair("candidate", "reference", topic == t) for t in cc["topics"]}
    out = {"havuz": {"soru": int(len(df)), "benzersiz_pasaj": len(passages), "cekidirici_sha256": dhash},
           "sistemler": {k: {"genel": summarize(v), "konu": {t: summarize(v, topic == t) for t in cc["topics"]}} for k, v in M.items()},
           "tohum_tablosu": {k: {str(s): float(m["ndcg"].mean()) for s, m in v.items()} for k, v in per_seed.items()},
           "birincil": primary,
           "betimsel": {"reference-baseline": pair("reference", "baseline"), "candidate-baseline": pair("candidate", "baseline")},
           "sure_sn": round(time.time() - t0, 1)}
    with open(out_path, "x", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: out[k] for k in ("havuz", "tohum_tablosu", "birincil", "betimsel")}, ensure_ascii=False, indent=2))
    for k, v in out["sistemler"].items():
        g = v["genel"]
        print(f"{k:<10} nDCG {g['ndcg']['mean']:.4f}  R@10 {g['recall']['mean']:.4f}  MRR {g['mrr']['mean']:.4f}")


if __name__ == "__main__":
    main()
