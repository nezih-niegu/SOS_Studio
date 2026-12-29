# SOS Studio | Start here
Extract this ZIP to your Desktop. In Terminal run

    cd ~/Desktop/SOS_Studio_GitHub
    bash Run_SOS.command

Keep Terminal open while working. Press Control+C to stop. The editor opens in your browser. For the bundled study, use Hypotheses, ANOVA & Tree or Full report. No other ZIP, C++ compiler or scientific package is required for viewing. Python 3.8+ is required for the local application.

# SOS Studio | Source audit
Open SOS_Decision.html directly, or launch bash Run_SOS.command and choose ANOVA & Tree. The decision tab is a fixed analysis of the original CSV. Editing the SAS plots does not alter it. The descriptive plots count 60 recordings. Inference and the tree use 40 people.

## Reproduce
For viewing, no scientific libraries are required. To refit from the project folder with Python 3.11 or 3.12, run

    python3 -m venv .venv
    .venv/bin/python -m pip install -r analysis/requirements.txt
    .venv/bin/python analysis/compute.py
    .venv/bin/python analysis/render.py

Reload the decision page. The renderer uses the computed tables and tree with written interpretation specific to this checksum-locked snapshot. Do not reuse the narrative for new data. The two Welch F statistics were checked against SciPy unequal-variance t tests. The Brown–Forsythe calculation was checked against ANOVA on median-centred absolute deviations. The optional analysis/check.sas requires native SAS/STAT and is outside the SOS parser. It has not been run in SAS.

analysis/units.csv contains one row per ID, primary.csv and single.csv contain full precision results, and out_of_fold.csv contains held-out predictions. analysis.json stores tree splits, class counts and validation summaries. The separate permutation control permutes source labels after participant aggregation. Its exchangeability assumption may fail when sources have different recording protocols. Changes in repeated-measure availability can themselves encode source. Review source metadata before any use.


Double-click SOS_Report.html to view the static report. For editing, run bash Run_SOS.command in this folder. Plots open automatically. Scroll to see all four figures, hover on marks for values, and use each figure's SVG or PNG button. Export CSV includes statistics only. Save .sas includes the data step and current procedures.

SOS_Graphics.sas combines the supplied data step, tables and plots. Studio assembles this from SOS.sas and plots.sas each session. Edit the procedure area in the browser. Use one plot per PROC SGPLOT DATA=cardiac block. The Python graphics engine works with either statistics engine. The original C++ CLI handles tables only. Additional syntax example (input order, not time order)

    proc sgplot data=cardiac;
      series x=edad y=hr_mean / group=source;
    run;

Supported forms are illustrated in plots.sas. Frequency VBAR is limited to ten levels. Histograms use left-inclusive bins anchored to multiples of binwidth. Box plots use linearly interpolated quartiles and whiskers within 1.5 IQR. Defaults and rendering may differ from SAS. No native SAS validation, arbitrary datasets, full ODS or macros. Run python3 test_plots.py for graphics checks.

# SOS Studio | Mac
Extract the complete SOS_Studio folder. Run bash Run_SOS.command from Terminal in this folder or double-click the launcher. Python 3.8+ is required. No extra packages. Keep Terminal open. If your browser does not open, visit the local URL printed there. Press Ctrl+C in Terminal to stop.

The default analysis runs on startup. Click Frequencies, Data or Log to switch views. The data step is fixed to the bundled CSV. Modify VAR or TABLES, then use Command+Enter. Save .sas downloads the entire program with its data step. Export CSV downloads all current summary rows. Save before changing templates, resetting or refreshing. Edits only live in this browser session.

The Python engine works without compiling. To use C++ optionally run bash Build_CPP.command in a second Terminal in this directory. It runs the original CLI checks and opens a report. On success, click Run analysis again and check for C++17. If a compiled binary becomes unusable, rename build/sos to build/sos.disabled to restore Python mode.

The editor accepts the supported PROC MEANS, PROC FREQ and PROC SGPLOT patterns. CLASS supports source only. Use lowercase column names in saved programs. No uploading external data or arbitrary SAS execution. Numerical checks cover the default CSV and program only. Use the instructions below for the separate command-line demo.

## Statistical Open System
## Cardiac recordings • demo 0.1

The included SOS.sas reads the 19-column CSV directly. No model weights, raw waveforms, network connection or SAS licence are needed for the local C++ demo. It summarises existing recordings. It does not train the neural network or diagnose patients.

## Run on macOS or Linux

Extract SOS.zip. Open Terminal in the extracted SOS folder. If you saved the folder under Downloads, run

    cd ~/Downloads/SOS
    sh run.sh

Requires a C++17 compiler and Python 3.8+ (standard library only). On macOS, install the Apple Command Line Tools with xcode-select --install if c++ is missing. Check python3 --version and install Python 3 from https://www.python.org/downloads/ if needed. On Ubuntu use sudo apt install g++ python3. Windows users can run the Ubuntu commands in WSL.

The script builds build/sos, runs SOS.sas and checks every result against verify.py before replacing results/report.csv. Expected message is PASS | 60 recordings | 31 summary rows. Open results/report.csv directly to preview the checked output without installing anything.

For a live demonstration, change the VAR list in a copy of SOS.sas saved as demo.sas. After building, run

    ./build/sos demo.sas > results/custom.csv

The verifier is specific to the original script and snapshot. To recheck the bundled report, run python3 verify.py results/report.csv. The INPUT names must match the CSV header in order. Restore the original file from the ZIP if the checksum fails.

## Run independently in SAS

Upload SOS.sas and the CSV to SAS Studio. In a copy of the script, replace the quoted relative INFILE path with the full CSV path on the SAS server. Use a UTF-8 session. Submit the full program. In batch SAS, run sas SOS.sas from the SOS folder. Check the log for 60 observations and 19 variables, with no invalid input or truncation. The SAS procedures display their own tables in Results, not the SOS CSV. Compare N, NMISS, mean, sample SD, min, max and frequency counts and percentages by variable and level, allowing for display rounding. SAS may also show cumulative frequencies.

## Reading the output

Each recording has equal weight. Some PTB subjects have multiple recordings. The overall mean of hr_mean is 80.204 bpm (sample SD 13.671). MIT-BIH and PTB each contribute 30 records. The mean of simulated spo2_mean is 93.581. These are summaries of record means, not pooled beats or independent patient estimates.

- record_id and source identify a recording. edad, sexo, peso_kg and altura_m are retained as supplied, without interpreting their provenance.
- hr_series and rr_intervals remain quoted series read as text. The demo summarises hr_mean, spo2_mean and num_problemas.
- problema_principal, severidad_maxima and the four tiene_ flags describe the repository classifier. Flags may overlap. detalles and diagnosis are preserved as text. Do not treat generated labels as verified outcomes.
- In the report, ALL indicates the entire file. STD uses n minus one. Blank output cells are inapplicable. Percentages use all recordings for each one-way table.

## Scope and remaining work

The local interpreter implements one DATA/INFILE/INPUT block and the exact PROC MEANS (optional single CLASS) and one-way PROC FREQ forms shown. Keep the option order, semicolons and case of field names. It supports single-line CSV records and plain group labels. Unsupported syntax may fail. Only run trusted scripts. No general SAS compatibility, macro engine, PROC SQL, statistical modelling or SAS binary dataset support is claimed. Native SAS execution and cross-engine validation remain outstanding. For additional procedures, add parser rules and reference tests to src/sos.cpp and verify.py.

## Data provenance

Source project by Jesus Eduardo Escobar Meza (development) and Nezih Nieto Gutiérrez (original idea)
https://github.com/JesusWor/HealtHeartPredictionSystem

Snapshot from https://raw.githubusercontent.com/JesusWor/HealtHeartPredictionSystem/main/cardiac_dataset_classified.csv
The SHA-256 in verify.py identifies the exact bundled bytes. The main branch can change. The upstream README lists its project licence as pending. Confirm permission before redistributing the derived CSV. No upstream code or model weights are bundled.

Underlying data credited by the project to PhysioNet, MIT-BIH Arrhythmia Database and PTB Diagnostic ECG Database, version 1.0.0.
https://physionet.org/content/mitdb/1.0.0/
https://physionet.org/content/ptbdb/1.0.0/
https://opendatacommons.org/licenses/by/1-0/
Goldberger et al. (2000), Circulation 101, e215–e220. DOI 10.1161/01.CIR.101.23.e215.
