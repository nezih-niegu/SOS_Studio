/* Native SAS with SAS/STAT. Run from the project root or edit INFILE.
   Units already collapse MIT-BIH records 201 and 202.
   Read Welch for the two raw endpoints and the ordinary ANOVA F
   on absolute deviations for Brown-Forsythe. Raw p values only. */
data persons;
 infile 'analysis/units.csv' dsd firstobs=2 truncover;
 input source :$16. unit :$32. hr_mean spo2_mean recordings;
run;
proc sort data=persons; by source; run;
proc means data=persons noprint;
 by source;
 var hr_mean;
 output out=centres median=centre;
run;
data checks;
 merge persons centres(keep=source centre);
 by source;
 deviation=abs(hr_mean-centre);
run;
proc glm data=checks;
 class source;
 model hr_mean=source;
 means source / welch;
run;
quit;
proc glm data=checks;
 class source;
 model spo2_mean=source;
 means source / welch;
run;
quit;
proc glm data=checks;
 class source;
 model deviation=source;
run;
quit;
