import pandas as pd

# keywords: groups separated by ';' must ALL appear; '|' separates accepted alternatives
Q = [
 ("easy","What is the normal duration of the B.Tech programme for first-year entrants?","4 years (8 semesters)","4 year|four year|4-year|8 semester|eight semester","4, 5"),
 ("easy","What is the maximum duration allowed to complete the B.Tech programme from first year?","8 years","8 year|eight year","5"),
 ("easy","How many total credits are required for the 4-year B.Tech programme?","160","160","8, 12"),
 ("easy","What minimum attendance percentage is required in each subject?","85% (up to 10% condonation)","85","20"),
 ("easy","How many marks are allotted to CIE and to SEE for a course?","50 each","50","21, 22"),
 ("easy","How many credits does Internship-I carry?","2","2|two","13"),
 ("easy","What grade is given for withdrawal from a course?","W","w","9, 25"),
 ("easy","What is the minimum CGPA required for award of the degree?","5.00","5|5.0|5.00","29"),
 ("easy","How many credits is the Data Structures course in semester III?","4","4|four","14"),
 ("easy","In which semester do professional electives start?","Semester V","semester v|semester 5|fifth|v semester","16, 20"),
 ("hard","A student has 70% attendance in a subject. What happens?","Grade N, not allowed to write SEE","grade n|n grade|'n'|not allowed|not eligible|cannot|not permitted","20, 25"),
 ("hard","What is the minimum CIE and SEE score needed to pass a course?","40% in each and 40% of total","40%|40 percent|40 per cent","24"),
 ("hard","What CGPA is needed to be placed in First Class with Distinction?","7.00 or above","7|7.0|7.00","28"),
 ("hard","What happens when a student's CGPA is below 5.00?","Academic probation, limited to 16 credits","probation","27, 28"),
 ("hard","Compare the additional credits needed for Honours and for Minor.","At least 18 each","18|eighteen","29, 30, 31"),
 ("hard","What CGPA is required at the end of semester 4 to register for Honours?","7.5|7.50","7.5|7.50","29, 30"),
 ("hard","How many AICTE activity points must a lateral entry student earn?","75","75","29"),
 ("hard","What is the maximum number of credits a student can register for in the summer semester?","16","16","25, 26"),
 ("hard","Is a student who cleared an F grade later eligible for a gold medal?","No","no|not eligible|not be eligible","33, 34"),
 ("hard","How many credits are needed before a student can submit the major project?","122","122","20, 27, 28"),
 ("unanswerable","What is the annual tuition fee for this programme?","Not in document","",""),
 ("unanswerable","How much is the hostel fee per year?","Not in document","",""),
 ("unanswerable","What was the average placement salary last year?","Not in document","",""),
 ("unanswerable","What KCET cutoff rank is needed for admission?","Not in document","",""),
 ("unanswerable","What are the opening hours of the central library?","Not in document","",""),
]
df = pd.DataFrame(Q, columns=["type","question","expected","keywords","gold_pages"])
df.insert(0, "id", range(1, len(df) + 1))
assert df.type.value_counts().to_dict() == {"easy":10,"hard":10,"unanswerable":5}
df.to_csv("data/questions.csv", index=False)
print("Wrote data/questions.csv")
