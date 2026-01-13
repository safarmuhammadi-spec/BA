********************************************************************************
* BA THESIS ANALYSIS: Ethnic Identity as Moderator of Income-Happiness Relationship
* Research Question: Does ethnic identity moderate the income-SWB relationship?
* Author: Safar Muhammadi
* Date: December 31, 2025
********************************************************************************

clear all
set more off
set maxvar 10000

* Set working directory
cd "/home/user/BA"

* Load the dataset (note: filename has space)
use "final_replication_data_Asia Foundation.dta", clear

********************************************************************************
* STEP 1: DATA PREPARATION
********************************************************************************

* Exclude year 2021 (Taliban takeover)
drop if year == 2021

* Keep only years 2014-2019 for main analysis
keep if year >= 2014 & year <= 2019

* Check sample size
count
display "Sample size after excluding 2021: " _N

* Verify key variables exist
describe happiness_ordered income_cat9 hazara tajik pashtun uzbek province year

********************************************************************************
* STEP 2: DESCRIPTIVE STATISTICS
********************************************************************************

* Create output directory for results
capture mkdir results

* Overall descriptive statistics
estpost summarize happiness_ordered income_cat9 financialhh physicalchh ///
    wellbeing_hh food_quality corruption_dlife nmood sdemocracy trust_gov ///
    no_edu primary_edu secondary_edu higher_edu ///
    age2635 age3645 age4655 age55over hhsize ///
    single married gender electricity info_tv info_net ///
    hazara tajik pashtun uzbek

esttab using "results/table1_descriptive_overall.rtf", ///
    cells("mean(fmt(3)) sd(fmt(3)) count(fmt(0))") ///
    title("Table 1A: Descriptive Statistics - Overall Sample") ///
    nonumber nomtitle label replace

* Descriptive statistics by ethnic group
* Generate ethnic group identifier for easier tabulation
gen ethnic_group = .
replace ethnic_group = 1 if pashtun == 1
replace ethnic_group = 2 if tajik == 1
replace ethnic_group = 3 if hazara == 1
replace ethnic_group = 4 if uzbek == 1

label define ethnic_lbl 1 "Pashtun" 2 "Tajik" 3 "Hazara" 4 "Uzbek"
label values ethnic_group ethnic_lbl

* Sample composition by ethnicity
tab ethnic_group, missing
tab ethnic_group year

* Mean happiness by ethnicity
table ethnic_group, stat(mean happiness_ordered) stat(sd happiness_ordered) stat(count happiness_ordered)

* Mean income by ethnicity
table ethnic_group, stat(mean income_cat9) stat(sd income_cat9) stat(count income_cat9)

* Cross-tabulation: Happiness and Income by Ethnicity
bysort ethnic_group: summarize happiness_ordered income_cat9

* Export descriptive statistics by ethnic group
estpost tabstat happiness_ordered income_cat9 financialhh physicalchh ///
    wellbeing_hh food_quality age2635 age3645 age4655 age55over ///
    primary_edu secondary_edu higher_edu gender married hhsize ///
    electricity info_tv info_net, ///
    by(ethnic_group) statistics(mean sd) columns(statistics)

esttab using "results/table1_descriptive_by_ethnicity.rtf", ///
    main(mean) aux(sd) nostar unstack nonote nomtitle nonumber ///
    title("Table 1B: Descriptive Statistics by Ethnic Group") ///
    label replace

********************************************************************************
* STEP 3: MAIN REGRESSION MODELS - PROGRESSIVE SPECIFICATION
* OLS Regression with Income × Ethnicity Interactions
* Reference group: Pashtun (omitted)
********************************************************************************

display ""
display "========================================="
display "RUNNING PROGRESSIVE REGRESSION MODELS"
display "========================================="
display ""

* Model 1: Income + Ethnicity dummies + Province FE + Year FE
reg happiness_ordered income_cat9 hazara tajik uzbek ///
    i.province i.year, vce(cluster province)
estimates store model1
estadd local province_fe "Yes"
estadd local year_fe "Yes"
estadd local controls_demo "No"
estadd local controls_edu "No"
estadd local controls_hh "No"
estadd local controls_econ "No"
estadd local controls_inst "No"

* Model 2: Add Income × Ethnicity Interactions (KEY MODEL)
reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    i.province i.year, vce(cluster province)
estimates store model2
estadd local province_fe "Yes"
estadd local year_fe "Yes"
estadd local controls_demo "No"
estadd local controls_edu "No"
estadd local controls_hh "No"
estadd local controls_econ "No"
estadd local controls_inst "No"

* Model 3: Add Demographics
reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    i.province i.year, vce(cluster province)
estimates store model3
estadd local province_fe "Yes"
estadd local year_fe "Yes"
estadd local controls_demo "Yes"
estadd local controls_edu "No"
estadd local controls_hh "No"
estadd local controls_econ "No"
estadd local controls_inst "No"

* Model 4: Add Education
reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    i.province i.year, vce(cluster province)
estimates store model4
estadd local province_fe "Yes"
estadd local year_fe "Yes"
estadd local controls_demo "Yes"
estadd local controls_edu "Yes"
estadd local controls_hh "No"
estadd local controls_econ "No"
estadd local controls_inst "No"

* Model 5: Add Household Characteristics
reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize ///
    i.province i.year, vce(cluster province)
estimates store model5
estadd local province_fe "Yes"
estadd local year_fe "Yes"
estadd local controls_demo "Yes"
estadd local controls_edu "Yes"
estadd local controls_hh "Yes"
estadd local controls_econ "No"
estadd local controls_inst "No"

* Model 6: Add Economic/Living Conditions
reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    i.province i.year, vce(cluster province)
estimates store model6
estadd local province_fe "Yes"
estadd local year_fe "Yes"
estadd local controls_demo "Yes"
estadd local controls_edu "Yes"
estadd local controls_hh "Yes"
estadd local controls_econ "Yes"
estadd local controls_inst "No"

* Model 7: Add Institutional/Political Variables
reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    corruption_dlife nmood sdemocracy trust_gov ///
    i.province i.year, vce(cluster province)
estimates store model7
estadd local province_fe "Yes"
estadd local year_fe "Yes"
estadd local controls_demo "Yes"
estadd local controls_edu "Yes"
estadd local controls_hh "Yes"
estadd local controls_econ "Yes"
estadd local controls_inst "Yes"

* Model 8: FULL MODEL - Add Information Access (FINAL MODEL)
reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    corruption_dlife nmood sdemocracy trust_gov ///
    info_tv info_net ///
    i.province i.year, vce(cluster province)
estimates store model8
estadd local province_fe "Yes"
estadd local year_fe "Yes"
estadd local controls_demo "Yes"
estadd local controls_edu "Yes"
estadd local controls_hh "Yes"
estadd local controls_econ "Yes"
estadd local controls_inst "Yes"

* Export all 8 models to Table 2
esttab model1 model2 model3 model4 model5 model6 model7 model8 ///
    using "results/table2_main_regressions.rtf", ///
    b(3) se(3) r2 ar2 ///
    star(* 0.10 ** 0.05 *** 0.01) ///
    title("Table 2: Main Regression Results - Progressive Specification") ///
    mtitles("Model 1" "Model 2" "Model 3" "Model 4" "Model 5" "Model 6" "Model 7" "Model 8 (Full)") ///
    scalars("province_fe Province FE" "year_fe Year FE" ///
            "controls_demo Demographics" "controls_edu Education" ///
            "controls_hh Household" "controls_econ Economic" "controls_inst Institutional") ///
    label replace ///
    keep(income_cat9 1.hazara 1.tajik 1.uzbek ///
         1.hazara#c.income_cat9 1.tajik#c.income_cat9 1.uzbek#c.income_cat9 ///
         financialhh physicalchh wellbeing_hh food_quality ///
         corruption_dlife nmood sdemocracy trust_gov ///
         primary_edu secondary_edu higher_edu ///
         age2635 age3645 age4655 age55over gender married) ///
    order(income_cat9 1.hazara 1.tajik 1.uzbek ///
          1.hazara#c.income_cat9 1.tajik#c.income_cat9 1.uzbek#c.income_cat9)

********************************************************************************
* STEP 4: MARGINAL EFFECTS AND HYPOTHESIS TESTS
********************************************************************************

display ""
display "========================================="
display "CALCULATING MARGINAL EFFECTS"
display "========================================="
display ""

* Re-run full model for marginal effects
quietly reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    corruption_dlife nmood sdemocracy trust_gov ///
    info_tv info_net ///
    i.province i.year, vce(cluster province)

* Calculate marginal effect of income for each ethnic group
* Pashtun (reference): just the income coefficient
margins, dydx(income_cat9) at(hazara=0 tajik=0 uzbek=0)
matrix me_pashtun = r(table)

* Hazara
margins, dydx(income_cat9) at(hazara=1 tajik=0 uzbek=0)
matrix me_hazara = r(table)

* Tajik
margins, dydx(income_cat9) at(hazara=0 tajik=1 uzbek=0)
matrix me_tajik = r(table)

* Uzbek
margins, dydx(income_cat9) at(hazara=0 tajik=0 uzbek=1)
matrix me_uzbek = r(table)

* Display marginal effects
display ""
display "MARGINAL EFFECTS OF INCOME BY ETHNIC GROUP:"
display "============================================"
display "Pashtun (reference):  " me_pashtun[1,1] " (SE = " me_pashtun[2,1] ", p = " me_pashtun[4,1] ")"
display "Hazara:               " me_hazara[1,1] " (SE = " me_hazara[2,1] ", p = " me_hazara[4,1] ")"
display "Tajik:                " me_tajik[1,1] " (SE = " me_tajik[2,1] ", p = " me_tajik[4,1] ")"
display "Uzbek:                " me_uzbek[1,1] " (SE = " me_uzbek[2,1] ", p = " me_uzbek[4,1] ")"

* Test pairwise differences in slopes
display ""
display "PAIRWISE SLOPE COMPARISONS:"
display "============================"

* Difference: Hazara vs Pashtun
margins, dydx(income_cat9) at(hazara=(0 1) tajik=0 uzbek=0) contrast(atcontrast(ar._at) nowald)
display "Hazara vs Pashtun: See output above"

* Difference: Tajik vs Pashtun
margins, dydx(income_cat9) at(hazara=0 tajik=(0 1) uzbek=0) contrast(atcontrast(ar._at) nowald)
display "Tajik vs Pashtun: See output above"

* Difference: Hazara vs Tajik
margins, dydx(income_cat9) at(hazara=(0 1) tajik=(0 1) uzbek=0) contrast(atcontrast(ar._at) nowald)
display "Hazara vs Tajik: See output above"

********************************************************************************
* STEP 5: HYPOTHESIS TESTS
********************************************************************************

display ""
display "========================================="
display "HYPOTHESIS TESTING"
display "========================================="
display ""

* Re-run full model
quietly reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    corruption_dlife nmood sdemocracy trust_gov ///
    info_tv info_net ///
    i.province i.year, vce(cluster province)

* H1: Income positively affects SWB (test β1 > 0)
display "H1: Income positively affects subjective well-being"
test income_cat9 = 0
display "Coefficient on income: " _b[income_cat9]

* H2: Ethnic identity moderates the income-SWB relationship (joint test of interactions)
display ""
display "H2: Ethnic identity moderates income-SWB relationship (joint significance of interactions)"
test 1.hazara#c.income_cat9 1.tajik#c.income_cat9 1.uzbek#c.income_cat9

* H3a vs H3b: Test the Hazara interaction coefficient
display ""
display "H3a (Aspirations Effect): Income effect WEAKER for Hazaras (negative interaction)"
display "H3b (Trauma Effect): Income effect STRONGER for Hazaras (positive interaction)"
display ""
display "Hazara × Income coefficient: " _b[1.hazara#c.income_cat9]
test 1.hazara#c.income_cat9 = 0
local hazara_int = _b[1.hazara#c.income_cat9]
if `hazara_int' < 0 {
    display "Result: NEGATIVE interaction - Supports H3a (Aspirations Effect)"
}
else if `hazara_int' > 0 {
    display "Result: POSITIVE interaction - Supports H3b (Trauma Effect)"
}

* H4: Tajiks fall between Hazaras and Pashtuns
display ""
display "H4: Tajiks fall between Hazaras and Pashtuns in income-SWB slope"
display "Tajik × Income coefficient: " _b[1.tajik#c.income_cat9]
test 1.tajik#c.income_cat9 = 0

********************************************************************************
* STEP 6: VISUALIZATION - Income-Happiness by Ethnicity
********************************************************************************

display ""
display "========================================="
display "CREATING VISUALIZATIONS"
display "========================================="
display ""

* Re-run full model
quietly reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    corruption_dlife nmood sdemocracy trust_gov ///
    info_tv info_net ///
    i.province i.year, vce(cluster province)

* Calculate predicted happiness by income category for each ethnic group
margins, at(income_cat9=(1(1)9) hazara=0 tajik=0 uzbek=0) ///
         at(income_cat9=(1(1)9) hazara=1 tajik=0 uzbek=0) ///
         at(income_cat9=(1(1)9) hazara=0 tajik=1 uzbek=0) ///
         at(income_cat9=(1(1)9) hazara=0 tajik=0 uzbek=1)

* Create marginsplot
marginsplot, ///
    title("Figure 1: Income-Happiness Relationship by Ethnicity", size(medium)) ///
    xtitle("Income Category (1-9)", size(small)) ///
    ytitle("Predicted Happiness", size(small)) ///
    xlabel(1(1)9) ///
    ylabel(, format(%3.2f)) ///
    plot1opts(lcolor(red) lpattern(solid) lwidth(medthick) mcolor(red) msymbol(circle)) ///
    plot2opts(lcolor(blue) lpattern(dash) lwidth(medthick) mcolor(blue) msymbol(triangle)) ///
    plot3opts(lcolor(green) lpattern(longdash) lwidth(medthick) mcolor(green) msymbol(square)) ///
    plot4opts(lcolor(orange) lpattern(shortdash) lwidth(medthick) mcolor(orange) msymbol(diamond)) ///
    ci1opts(color(red%20)) ///
    ci2opts(color(blue%20)) ///
    ci3opts(color(green%20)) ///
    ci4opts(color(orange%20)) ///
    legend(order(1 "Pashtun (Reference)" 2 "Hazara" 3 "Tajik" 4 "Uzbek") ///
           pos(6) rows(1) size(small)) ///
    name(ethnic_income_happiness, replace)

graph export "results/figure1_income_happiness_by_ethnicity.png", replace width(1200)

********************************************************************************
* STEP 7: ROBUSTNESS CHECKS
********************************************************************************

display ""
display "========================================="
display "ROBUSTNESS CHECKS"
display "========================================="
display ""

* Robustness Check 1: Ordered Logit instead of OLS
display "Robustness Check 1: Ordered Logit"
ologit happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    corruption_dlife nmood sdemocracy trust_gov ///
    info_tv info_net ///
    i.province i.year, vce(cluster province)
estimates store robust1

* Robustness Check 2: Income as categorical dummies
display "Robustness Check 2: Income as Categorical Dummies"
reg happiness_ordered i.income_cat9##i.hazara i.income_cat9##i.tajik i.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    corruption_dlife nmood sdemocracy trust_gov ///
    info_tv info_net ///
    i.province i.year, vce(cluster province)
estimates store robust2

* Robustness Check 3: Region-level clustering
display "Robustness Check 3: Region-level Clustering"
reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    corruption_dlife nmood sdemocracy trust_gov ///
    info_tv info_net ///
    i.province i.year, vce(cluster region)
estimates store robust3

* Robustness Check 4: Rural subsample only
display "Robustness Check 4: Rural Subsample"
reg happiness_ordered c.income_cat9##i.hazara c.income_cat9##i.tajik c.income_cat9##i.uzbek ///
    age2635 age3645 age4655 age55over gender single married ///
    primary_edu secondary_edu higher_edu ///
    hhsize financialhh physicalchh wellbeing_hh food_quality electricity ///
    corruption_dlife nmood sdemocracy trust_gov ///
    info_tv info_net ///
    i.province i.year if rural == 1, vce(cluster province)
estimates store robust4

* Export robustness checks focusing on key coefficients
esttab model8 robust1 robust2 robust3 robust4 ///
    using "results/table5_robustness_checks.rtf", ///
    b(3) se(3) r2 ///
    star(* 0.10 ** 0.05 *** 0.01) ///
    title("Table 5: Robustness Checks") ///
    mtitles("Baseline OLS" "Ordered Logit" "Income Dummies" "Region Cluster" "Rural Only") ///
    label replace ///
    keep(income_cat9 1.hazara 1.tajik 1.uzbek ///
         1.hazara#c.income_cat9 1.tajik#c.income_cat9 1.uzbek#c.income_cat9) ///
    order(income_cat9 1.hazara 1.tajik 1.uzbek ///
          1.hazara#c.income_cat9 1.tajik#c.income_cat9 1.uzbek#c.income_cat9)

********************************************************************************
* STEP 8: EXPORT MARGINAL EFFECTS AND HYPOTHESIS TEST RESULTS
********************************************************************************

* Create a matrix to store marginal effects results
matrix me_results = J(4, 4, .)

* Fill in the matrix (row 1=coefficient, 2=SE, 3=t-stat, 4=p-value)
matrix me_results[1,1] = me_pashtun[1,1]  // Pashtun coefficient
matrix me_results[1,2] = me_pashtun[2,1]  // Pashtun SE
matrix me_results[1,3] = me_pashtun[3,1]  // Pashtun t-stat
matrix me_results[1,4] = me_pashtun[4,1]  // Pashtun p-value

matrix me_results[2,1] = me_hazara[1,1]
matrix me_results[2,2] = me_hazara[2,1]
matrix me_results[2,3] = me_hazara[3,1]
matrix me_results[2,4] = me_hazara[4,1]

matrix me_results[3,1] = me_tajik[1,1]
matrix me_results[3,2] = me_tajik[2,1]
matrix me_results[3,3] = me_tajik[3,1]
matrix me_results[3,4] = me_tajik[4,1]

matrix me_results[4,1] = me_uzbek[1,1]
matrix me_results[4,2] = me_uzbek[2,1]
matrix me_results[4,3] = me_uzbek[3,1]
matrix me_results[4,4] = me_uzbek[4,1]

matrix rownames me_results = Pashtun Hazara Tajik Uzbek
matrix colnames me_results = Coefficient Std_Error t_stat p_value

* Display the matrix
display ""
display "========================================="
display "TABLE 3: MARGINAL EFFECTS BY ETHNICITY"
display "========================================="
matrix list me_results

********************************************************************************
* STEP 9: GENERATE SUMMARY INTERPRETATION LOG
********************************************************************************

display ""
display "========================================="
display "ANALYSIS COMPLETE!"
display "========================================="
display ""
display "OUTPUT FILES CREATED:"
display "  - results/table1_descriptive_overall.rtf"
display "  - results/table1_descriptive_by_ethnicity.rtf"
display "  - results/table2_main_regressions.rtf"
display "  - results/figure1_income_happiness_by_ethnicity.png"
display "  - results/table5_robustness_checks.rtf"
display ""
display "KEY FINDINGS:"
display "  See regression output above for detailed results"
display "  Check interaction coefficients for ethnic moderation effects"
display "  Review marginal effects by ethnic group"
display "  Examine hypothesis test results"
display ""

log close _all

********************************************************************************
* END OF ANALYSIS
********************************************************************************
