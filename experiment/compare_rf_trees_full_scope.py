"""Compare the 30-tree and 60-tree Random Forest scores on validation."""

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_curve


def main():
    ids = ["source_file", "source_row"]
    metadata = [*ids, "Label", "target"]
    paths = {
        30: "results/day4_rf_full_scope_validation.parquet",
        60: "results/day4_rf_full_scope_60trees_validation.parquet",
    }
    frames = {
        trees: pd.read_parquet(path).sort_values(ids).reset_index(drop=True)
        for trees, path in paths.items()
    }
    pd.testing.assert_frame_equal(frames[30][metadata], frames[60][metadata])
    y = frames[30]["target"].to_numpy()
    n_attack = int((y == 1).sum())
    n_benign = int((y == 0).sum())

    for trees, data in frames.items():
        p = data["p_attack"].to_numpy()
        fpr, recall, thresholds = roc_curve(y, p, drop_intermediate=False)
        fp = np.rint(fpr * n_benign).astype(int)
        tp = np.rint(recall * n_attack).astype(int)
        f1 = 2 * tp / (n_attack + tp + fp)
        eligible = np.flatnonzero(fp <= n_benign // 100)

        print(f"{trees} trees | AP={average_precision_score(y, p):.8f}")
        for rule, index in [
            ("Max F1", np.argmax(f1)),
            ("Max recall @ FPR <= 1%", eligible[np.argmax(tp[eligible])]),
        ]:
            print(f"{rule} | threshold={thresholds[index]:.12g} | F1={f1[index]:.8f} "
                  f"| recall={recall[index]:.6%} | FPR={fpr[index]:.6%} "
                  f"| FP={fp[index]} | FN={n_attack - tp[index]}")


if __name__ == "__main__":
    main()
