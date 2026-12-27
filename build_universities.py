from openpyxl import Workbook
from openpyxl.styles import Font, Alignment

UNI = "https://www.nirfindia.org/nirfpdfcdn/2025/pdf/Report/IR2025_Report.pdf"
ENG = "https://collegesgyan.com/blog/nirf-ranked-engineering-colleges/"
ENG2 = "https://ipsrsolutions.com/academix/nirf-2025-engineering-rankings-insights-and-analysis-of-indias-top-100-engineering-institutions/"
IOE = "https://anantamias.com/nirf-ranking-2026/"
# name, city, NIRF 2025 university rank, NIRF 2025 engineering rank (None = not confirmed), private IoE
D = [("Manipal Academy of Higher Education","Manipal",3,None,1),("BITS Pilani","Pilani",7,11,1),
("Amrita Vishwa Vidyapeetham","Coimbatore",8,23,1),("SRM Institute of Science and Technology","Chennai",11,14,0),
("Vellore Institute of Technology","Vellore",14,16,1),("Siksha 'O' Anusandhan","Bhubaneswar",15,22,0),
("KIIT","Bhubaneswar",17,36,0),("Chandigarh University","Mohali",19,31,0),("Amity University","Noida",22,37,0),
("Symbiosis International","Pune",24,46,0),("Thapar Institute","Patiala",26,29,0),("KL University (KLEF)","Vaddeswaram",26,35,0),
("Kalasalingam Academy","Krishnankoil",28,33,0),("SASTRA","Thanjavur",29,40,0),("Lovely Professional University","Phagwara",31,48,0),
("UPES","Dehradun",45,43,0),("Graphic Era University","Dehradun",48,56,0),("NMIMS","Mumbai",52,55,0),
("Sathyabama Institute","Chennai",53,53,0),("Shiv Nadar University","Greater Noida",57,None,1),
("Manipal University Jaipur","Jaipur",58,None,0),("Jain University","Bengaluru",62,None,0),
("Christ University","Bengaluru",63,None,0),("Vignan's Foundation","Guntur",70,None,0),("Chitkara University","Rajpura",78,89,0)]
assert len(D) == 25

wb = Workbook(); ws = wb.active; ws.title = "Scoring"
ws.append(["Position","University","City","NIRF Univ rank 2025","NIRF Engg rank 2025","Private IoE (1=yes)",
           "Univ points /45","Engg points /40","IoE points /15","Total /100","Univ source","Engg source","IoE source"])
def total(d):
    return 45*(101-d[2])/100 + (40*(101-d[3])/100 if d[3] else 0) + 15*d[4]
for i, d in enumerate(sorted(D, key=total, reverse=True), 1):
    r = i + 1
    ws.append([i, d[0], d[1], d[2], d[3] if d[3] else "not confirmed", d[4],
      f"=Weights!$B$2*(101-D{r})/100", f"=IF(ISNUMBER(E{r}),Weights!$B$3*(101-E{r})/100,0)",
      f"=Weights!$B$4*F{r}", f"=SUM(G{r}:I{r})", UNI,
      (ENG2 if d[0].startswith("Chitkara") else ENG) if d[3] else "", IOE if d[4] else ""])
    for c in "GHIJ": ws[f"{c}{r}"].number_format = "0.0"
w = wb.create_sheet("Weights")
for row in [["Feature","Points","Why it matters for an AI-enabled campus"],
 ["NIRF university rank",45,"Proxy for academic capacity, faculty and research base that can adopt AI tools"],
 ["NIRF engineering rank",40,"Proxy for CS/AI programme strength, the likely first users"],
 ["Private Institution of Eminence",15,"Proxy for autonomy to change curriculum and pilot new systems"]]: w.append(row)
t = wb.create_sheet("Top five")
t.append(["Position","University","Why it is at the top"])
for row in [
 [1,"BITS Pilani","University rank 7 and the best engineering rank in this list (11), plus IoE status."],
 [2,"Vellore Institute of Technology","University rank 14, engineering rank 16 and IoE status."],
 [3,"Amrita Vishwa Vidyapeetham","University rank 8, engineering rank 23 and IoE status."],
 [4,"SRM Institute of Science and Technology","University rank 11 and engineering rank 14; no IoE points."],
 [5,"Siksha 'O' Anusandhan","University rank 15 and engineering rank 22; no IoE points."]]: t.append(row)
n = wb.create_sheet("Limitations")
for line in ["The three features are public proxies. They do not measure budget, AI infrastructure or buying intent.",
 "Engineering ranks and IoE status come from secondary sites. Verify them on nirfindia.org before submitting.",
 "'not confirmed' engineering ranks score 0, which lowers Manipal, Shiv Nadar and others. Fill them in if you find them.",
 "Uses NIRF 2025. Check whether NIRF 2026 is published and update the ranks if so.",
 "Private status was classified by hand. Medical-focused universities were left out.",
 "After editing ranks, re-sort by Total; positions and the Top five sheet do not update on their own."]: n.append([line])
for s in wb.worksheets:
    for c in s[1]: c.font = Font(bold=True)
for k,v in dict(A=9,B=40,C=15,D=19,E=19,F=18,G=15,H=15,I=15,J=12,K=30,L=30,M=30).items(): ws.column_dimensions[k].width=v
w.column_dimensions["A"].width=34; w.column_dimensions["C"].width=80
t.column_dimensions["B"].width=40; t.column_dimensions["C"].width=85
n.column_dimensions["A"].width=110
ws.freeze_panes="C2"
wb.save("results/university_ranking.xlsx")
