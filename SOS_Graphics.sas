/* SOS | Statistical Open System
   Descriptive audit of recordings, not distinct people.
   SpO2 is simulated. Flags are repository outputs, not clinical truth.
   Run from the SOS directory. SAS Studio users can edit the INFILE path. */
data cardiac;
  infile 'data/cardiac_dataset_classified.csv' dsd dlm=',' firstobs=2 lrecl=1048576 truncover;
  input record_id :$64. edad sexo peso_kg altura_m hr_mean
        hr_series :$8192. spo2_mean rr_intervals :$8192. source :$16.
        problema_principal :$32. tiene_bradicardia tiene_taquicardia
        tiene_arritmia tiene_hipoxemia severidad_maxima :$32.
        detalles :$1024. num_problemas diagnosis :$128.;
run;

proc means data=cardiac n nmiss mean std min max;
  var hr_mean spo2_mean num_problemas;
run;

proc means data=cardiac n nmiss mean std min max;
  class source;
  var hr_mean spo2_mean num_problemas;
run;

proc freq data=cardiac;
  tables source problema_principal severidad_maxima num_problemas
         tiene_bradicardia tiene_taquicardia tiene_arritmia tiene_hipoxemia / missing;
run;

proc sgplot data=cardiac;
  title "Heart rate distribution";
  histogram hr_mean / scale=count binwidth=10;
  xaxis label="Mean heart rate (bpm)";
run;
title;

proc sgplot data=cardiac;
  title "Heart rate and simulated oxygen saturation";
  scatter x=hr_mean y=spo2_mean / group=source;
  xaxis label="Mean heart rate (bpm)";
  yaxis label="Simulated SpO2 (%)";
run;
title;

proc sgplot data=cardiac;
  title "Heart rate by recording source";
  vbox hr_mean / category=source;
  yaxis label="Mean heart rate (bpm)";
run;
title;

proc sgplot data=cardiac;
  title "Primary classifier label";
  vbar problema_principal;
  xaxis label="Repository label";
run;
title;
