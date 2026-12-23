import re, pandas as pd, streamlit as st
from core import *
st.set_page_config(page_title="NutriBot",page_icon="🥗",layout="centered")
st.markdown("""<style>.stApp{background:linear-gradient(160deg,#fff,#eef2ff 55%,#f5f0ff);color:#1e1b4b}
header[data-testid=stHeader]{background:transparent}[data-testid=stSidebar]{background:#f5f3ff}
.hero{background:linear-gradient(100deg,#2563eb,#7c3aed);color:#fff;padding:22px;border-radius:18px;margin-bottom:16px}
.hero h1{color:#fff;margin:0;padding:0}[data-testid=stChatMessage]{background:#fff;border:1px solid #ddd6fe;border-radius:14px}</style>""",unsafe_allow_html=True)
@st.cache_resource
def load():
    df=pd.read_excel("nutrition_data.xlsx",sheet_name="Foods"); enc,clf,*_=train(df); return df,enc,clf
df,enc,clf=load()
L={"en":{"hi":"Hello! Ask me about a food, calories, meals or eating habits.","unk":"I did not understand, or this food is not in my database. Try: “calories in banana”.","bye":"You're welcome! Enjoy your meals.","meal":"Meal idea (100 g of each)","in":"Type your question…",
"tips":["Fill half your plate with vegetables and fruit.","Drink water regularly and limit sugary drinks.","Prefer whole grains and legumes.","Eat slowly and keep regular meals."],"med":"General information, not medical advice."},
"fr":{"hi":"Bonjour ! Posez-moi une question sur un aliment, les calories, les repas ou les habitudes.","unk":"Je n'ai pas compris, ou cet aliment n'est pas dans ma base. Essayez : « calories de la banane ».","bye":"Avec plaisir ! Bon appétit.","meal":"Idée de repas (100 g de chaque)","in":"Écrivez votre question…",
"tips":["Remplissez la moitié de l'assiette de légumes et fruits.","Buvez de l'eau régulièrement, limitez les boissons sucrées.","Préférez les céréales complètes et les légumineuses.","Mangez lentement, à heures régulières."],"med":"Information générale, pas un avis médical."},
"ar":{"hi":"مرحبا! اسألني عن الأطعمة أو السعرات أو الوجبات أو العادات الغذائية.","unk":"لم أفهم، أو هذا الطعام غير موجود في قاعدتي. جرّب: «سعرات الموز».","bye":"على الرحب والسعة! بالصحة والعافية.","meal":"اقتراح وجبة (100 غ من كل صنف)","in":"اكتب سؤالك…",
"tips":["اجعل نصف طبقك خضرا وفواكه.","اشرب الماء بانتظام وقلل المشروبات المحلاة.","اختر الحبوب الكاملة والبقوليات.","كُل ببطء وفي أوقات منتظمة."],"med":"معلومات عامة وليست نصيحة طبية."}}
with st.sidebar:
    lang=st.selectbox("Language / Langue / اللغة",["en","fr","ar"],format_func={"en":"English","fr":"Français","ar":"العربية"}.get)
    diet=st.selectbox("Preference",["balanced","vegetarian","high protein","low calorie"])
    halal=st.checkbox("No pork / Sans porc / بدون خنزير",True)
    st.link_button("Data source","https://pypi.org/project/open-food-calories/")
x=L[lang]
if lang=="ar": st.markdown("<style>[data-testid=stChatMessage]{direction:rtl;text-align:right}</style>",unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🥗 NutriBot</h1>Smart nutrition assistant · EN · FR · العربية</div>',unsafe_allow_html=True)
def meal():
    d=df[~df.name_en.str.contains("raw")]
    if halal: d=d[~d.pork]
    proteins=["legumes","dairy_eggs"] if diet=="vegetarian" else ["legumes","meat","seafood"]
    out=[]; total=0
    for cats in (proteins,["grains"],["vegetables"],["fruits"]):
        c=d[d.category.isin(cats)]
        if diet=="high protein": c=c.nlargest(6,"protein_g")
        if diet=="low calorie": c=c.nsmallest(6,"kcal_per_100g")
        r=c.sample(1).iloc[0]; total+=r.kcal_per_100g; out.append(f"- {r['name_'+lang]} ({r.kcal_per_100g:.0f} kcal)")
    return f"**{x['meal']}**\n\n"+"\n".join(out)+f"\n\n**Total: {total:.0f} kcal**"
def reply(q):
    intent,conf=predict(enc,clf,q); food=find_food(df,q)
    if food is not None and intent not in ("calories","nutrition"): intent="nutrition"
    if conf<.4 and food is None: return x["unk"]
    if intent in ("calories","nutrition"):
        if food is None: return x["unk"]
        head=f"**{food['name_'+lang]}** (100 g): **{food.kcal_per_100g:.0f} kcal**"
        if intent=="calories": return head
        labels={"en":["Protein","Fat","Carbs","Fiber","Sugars"],"fr":["Protéines","Lipides","Glucides","Fibres","Sucres"],"ar":["بروتين","دهون","كربوهيدرات","ألياف","سكريات"]}[lang]
        cols=["protein_g","fat_g","carbs_g","fiber_g","sugars_g"]
        return head+"\n\n"+"\n".join(f"- {l}: {food[c]:g} g" for l,c in zip(labels,cols) if pd.notna(food[c]))
    if intent=="meal": return meal()
    if intent=="habits": return "\n".join(f"- {t}" for t in x["tips"])+f"\n\n_{x['med']}_"
    return x["hi"] if intent=="greet" else x["bye"]
h=st.session_state.setdefault("h",[])
st.chat_message("assistant").markdown(x["hi"])
q=st.chat_input(x["in"])
if q: h += [("user",q),("assistant",reply(q))]
for role,msg in h: st.chat_message(role).markdown(msg)
