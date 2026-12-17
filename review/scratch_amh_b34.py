import runpy,json
G=runpy.run_path('/home/user/work/review/decisions/amh_gloss.py')['G']
L={"an audit":"ኦዲት","an internship":"የሥራ ልምምድ","an invoice":"ኢንቮይስ","aquatic":"የውሃ ውስጥ","arteries":"ደም ቅዳዎች","arteries: away":"ደም ቅዳዎች፦ ከልብ ይወስዳሉ","attend, ask, reflect back":"ትኩረት ስጥ፣ ጠይቅ፣ መልሰህ ግለጽ","barter":"ልውውጥ","beat beat beat beat":"ምት ምት ምት ምት","carnivore":"ሥጋ በል","chisel":"መሮ","compound":"ድርብ","conductor":"አስተላላፊ","confidentiality":"ሚስጥር ጠባቂነት","deciduous":"ቅጠል አራጋፊ","disinfection":"ከጀርም ማጽዳት","ember":"ፍም","excavator":"ኤክስካቫተር","filtration":"ማጣራት","fins":"ክንፎች","fizzy drinks":"የሚያገሳ መጠጦች","formative":"ተከታታይ","gills":"የመተንፈሻ ስንጥቦች","hem":"የጫፍ ማጠፍ","herbivore":"ዕፅዋት በል","immune":"የበሽታ መከላከል","income minus expenses equals profit":"ገቢ ሲቀነስ ወጪ ትርፍ ይሆናል","insulator":"አግላይ","interest earned on interest":"በወለድ ላይ የሚገኝ ወለድ","inventory":"የዕቃ ክምችት","kindergarten":"መዋዕለ ሕፃናት","labelling":"መለያ መስጠት","lava (surface)":"ላቫ (በምድር ገጽ ላይ)","legend":"የካርታ መፍቻ","mark":"ነጥብ","milestone":"የዕድገት ደረጃ","not brushing":"ጥርስን አለመቦረሽ","nursery":"ቅድመ መደበኛ ትምህርት ቤት","optician":"የመነጽር ባለሙያ","ore":"የማዕድን ዓለት","pattern":"ንድፍ","pigment":"ቀለም ሰጪ ንጥረ ነገር","plaster":"ልስን","receive stock, count it, sell it":"ክምችቱን ተቀበል፣ ቁጠረው፣ ሽጠው","resume":"የሥራ ልምድ ማጠቃለያ","retrieval":"መልሶ ማውጣት","rinse":"ተለቅለቅ","résumé":"የሥራ ልምድ ማጠቃለያ","saw":"መጋዝ","scales":"ቅርፊቶች","scrub 20 s":"ለ20 s ፈትግ","seam":"ስፌት","shopping":"መገብየት","sole":"የእግር ውስጥ","solvent":"አሟሚ","spanner":"መፍቻ","summative":"ማጠቃለያ","tendon":"ጅማት","the equator and the Prime Meridian on a globe":"በሉል ላይ የምድር ወገብና ዋናው ኬንትሮስ","timber":"ጣውላ","transparent":"አስተላላፊ ብርሃን (ግልጽ)","turn_right()":"turn_right()","upside down":"ተገልብጦ","veins":"ደም መልሶች","veins: back":"ደም መልሶች፦ ወደ ልብ ይመልሳሉ","warranty":"ዋስትና","wrench":"መፍቻ"}
B=json.load(open('/home/user/work/review/amh_failedB_p13.json'))[300:]
out={}
for i,(e,_) in enumerate(B):
    out[i]=G.get(e) or L[e]
d3={k:v for k,v in out.items() if k<100}; d4={k-100:v for k,v in out.items() if k>=100}
open('/home/user/work/review/decisions/amh_uB3.py','w').write('D = '+repr(d3)+'\n')
open('/home/user/work/review/decisions/amh_uB4.py','w').write('D = '+repr(d4)+'\n')
print(len(d3),len(d4))
