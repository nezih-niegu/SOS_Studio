# SOS Studio · Statistical Open System

A local statistical workbench for exploring cardiac recordings with a small subset of SAS syntax. Edit procedures, inspect tables, export plots and examine how a decision tree distinguishes two recording sources.

![SOS Studio visual abstract. Adding simulated oxygen saturation to heart rate raised five-fold balanced accuracy for identifying the recording source from 59.9% to 82.9%.](docs/SOS_Visual_Abstract.png)

## Run locally

Python 3.8+ is sufficient for the web interface. Run these commands from the project root.

```bash
python3 prepare_data.py
python3 studio.py
```

The first command downloads the [source CSV](https://github.com/JesusWor/HealtHeartPredictionSystem) if absent, checks its SHA-256 and builds participant averages. Keep Terminal open while using the browser. Press Ctrl+C to stop. On macOS you can also launch with `bash Run_SOS.command` after preparing the data.

## What the demo tests

The four plots describe 60 recordings. The source audit averages repeated recordings into 40 participant summaries, including [MIT-BIH records 201 and 202](https://physionet.org/content/mitdb/1.0.0/mitdbdir/) from one person.

- **Mean heart rate.** Welch ANOVA found no clear difference between sources (Holm-adjusted p = 0.4724).
- **Heart-rate spread.** Brown–Forsythe gave adjusted p = 0.0202, rising to 0.0755 with one recording per person.
- **Simulated oxygen saturation.** PTB averaged 3.32 percentage points below MIT-BIH. The full tree selected only simulated SpO₂. This makes the simulator a priority for review.

Balanced accuracy averages the correct classification rates for each source. The scores above come from participant-level five-fold cross-validation. They measure source recognition. The study provides no estimate of clinical diagnostic accuracy.

## Explore and reproduce

| Task | Entry point |
| --- | --- |
| Run a procedure | Edit VAR or TABLES in [the example program](SOS_Graphics.sas) and press ⌘/Ctrl + Enter |
| Review the fixed study | Open SOS_Decision.html locally or choose **Hypotheses, ANOVA & Tree** |
| Verify tables and graphics | Run `python3 verify.py results/report.csv` and `python3 test_plots.py` |
| Refit the analysis or compile C++ | Follow the [technical guide](GUIDE.md) |
| Regenerate the visual abstract | After data preparation, install Matplotlib and run `python3 docs/visual.py` |

The editor supports selected MEANS, FREQ and SGPLOT statements on the cardiac snapshot. The ANOVA and tree run through separate Python scripts. Editing procedures does not refit those models.

## License and attribution

[MIT License](LICENSE) © 2026 Nezih Nieto Gutiérrez for original SOS Studio software and documentation. Third-party datasets and dependencies retain their own terms. The raw CSV and participant-level exports are excluded from Git. See [data provenance](GUIDE.md#data-provenance) for the upstream project and PhysioNet credits.
