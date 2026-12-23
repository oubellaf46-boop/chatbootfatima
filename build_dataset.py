import json, importlib.resources as ir, pandas as pd
from openpyxl.styles import Font, PatternFill
SOURCE="https://pypi.org/project/open-food-calories/"
REPO="https://github.com/chpalitom09-bot/Open-food-calories"
AR="""أرز أبيض نيء|أرز أبيض مطبوخ|معكرونة نيئة|معكرونة مطبوخة|صدر دجاج|لحم بقري مفروم|سلمون|حليب نصف دسم|جبن أبيض خالي الدسم|زبدة الفول السوداني|زيت الزيتون|تفاح|موز|أفوكادو|بروكلي|جزر|طماطم|خيار|عسل|سكر أبيض|كاتشب|مايونيز|شوكولاتة داكنة|كوكاكولا|عصير البرتقال|فراولة|توت العليق|توت أزرق|خوخ|مشمش|برقوق|كرز|أناناس|مانجو|كيوي|شمام|بطيخ|إجاص|ليمون|جريب فروت|برتقال|عنب|سبانخ|كوسة|باذنجان|فلفل أحمر|قرنبيط|بصل|ثوم|كراث|فطر|فجل|شمندر|كرفس|شريحة لحم خنزير|لحم خنزير مقدد|لحم خنزير|سجق الشوريزو|فخذ دجاج|ستيك بقري|سمك القد|سلمون مرقط|سمك الماكريل|قريدس|كركند|بلح البحر|محار|زبدة|جبن شيدر|موزاريلا|بارميزان|جبن بري|كامامبير|روكفور|جبن فيتا|إيمنتال|زبادي يوناني|سكير|حليب كامل الدسم|حليب خالي الدسم|أرز أسمر نيء|أرز أسمر مطبوخ|كينوا|عدس|جوز|كاجو|خردل|صلصة الصويا|خل بلسمي|زيت دوار الشمس|زيت جوز الهند|شوكولاتة بالحليب|رقائق البطاطس|ماء غازي|عصير التفاح|حليب الشوفان|توفو|تيمبيه|سيتان|تين|رمان|كلمنتين|بطن الخنزير|سمك القاروص|سمك موسى|سلمون مدخن|ريكوتا|جبن كونتي|مارغرين|زبادي|دقيق القمح|شراب القيقب|زيت الكانولا|فول سوداني|خبز القمح الكامل|كبد العجل|سجق مجفف|عصير الإجاص المخمر|فاصوليا بيضاء|زيت البندق|معكرونة القمح الكامل""".split("|")
PORK={"Pork chop","Bacon","Ham","Chorizo","Pork belly strips","Dry sausage"}
def build(path="nutrition_data.xlsx"):
    d=json.loads((ir.files("open_food_calories")/"assets"/"snapshot.json").read_text(encoding="utf-8"))
    d=d if isinstance(d,list) else d["foods"]
    g=[x for x in d if x.get("confidence")=="high"]
    assert len(g)==len(AR), "Version attendue : open-food-calories==1.1.1"
    keys=["kcal_per_100g","protein_g","fat_g","carbs_g","fiber_g","sugars_g","source"]
    df=pd.DataFrame([{"name_en":x["name"]["en"],"name_fr":x["name"]["fr"],"name_ar":a,"category":x["category"],
        "pork":x["name"]["en"] in PORK,**{k:x.get(k) for k in keys}} for x,a in zip(g,AR)])
    info=pd.DataFrame({"field":["Dataset","Data link","Repository","License","Values","Arabic names"],
        "value":["Open-Food-Calories 1.1.1 (entries marked high confidence)",SOURCE,REPO,"MIT","Per 100 g / 100 ml, CIQUAL or USDA","Translated for this project (to be reviewed)"]})
    with pd.ExcelWriter(path,engine="openpyxl") as w:
        df.to_excel(w,sheet_name="Foods",index=False); info.to_excel(w,sheet_name="Source",index=False)
        for ws in w.book:
            ws.freeze_panes="A2"
            for c in ws[1]: c.font=Font(name="Arial",bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="4338CA")
            for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=70 if ws.title=="Source" else 20
        for r in (3,4): c=w.book["Source"].cell(r,2); c.hyperlink=c.value; c.style="Hyperlink"
if __name__=="__main__": build()
