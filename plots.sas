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
