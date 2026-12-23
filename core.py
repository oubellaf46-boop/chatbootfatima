import re, random, unicodedata, pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.linear_model import LogisticRegression
NAME="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
INTENTS=["calories","nutrition","meal","habits","greet","thanks"]
T={ # phrases séparées par | ; {f} = aliment
"calories":"how many calories in {f}|calories of {f}|{f} calories|is {f} high in calories|energy in {f}|kcal for {f}|combien de calories dans {f}|calories de {f}|{f} calories svp|est ce que {f} est calorique|apport énergétique de {f}|kcal pour {f}|كم سعرة في {f}|سعرات {f}|كم عدد السعرات في {f}|هل {f} غني بالسعرات|الطاقة في {f}|كالوري {f}",
"nutrition":"protein in {f}|nutritional values of {f}|tell me about {f}|how much fat is in {f}|carbs and fiber of {f}|is {f} healthy|protéines dans {f}|valeurs nutritionnelles de {f}|parle moi de {f}|combien de graisses dans {f}|glucides et fibres de {f}|est ce que {f} est sain|البروتين في {f}|القيمة الغذائية ل {f}|معلومات عن {f}|كم دهون في {f}|الكربوهيدرات في {f}|هل {f} صحي",
"meal":"suggest a meal|what should i eat tonight|give me a lunch idea|vegetarian dinner please|high protein breakfast|a light low calorie menu|propose moi un repas|que manger ce soir|une idée de déjeuner|dîner végétarien svp|petit déjeuner riche en protéines|un menu léger|اقترح علي وجبة|ماذا آكل الليلة|فكرة للغداء|عشاء نباتي من فضلك|فطور غني بالبروتين|وجبة خفيفة قليلة السعرات",
"habits":"how to eat healthy|advice for good eating habits|how much water should i drink|tips to lose weight|should i skip breakfast|how to reduce sugar|comment manger sainement|conseils pour de bonnes habitudes alimentaires|combien d eau boire|astuces pour perdre du poids|faut il sauter le petit déjeuner|comment réduire le sucre|كيف آكل بشكل صحي|نصائح لعادات غذائية جيدة|كم من الماء أشرب|نصائح لإنقاص الوزن|هل أتخطى الفطور|كيف أقلل السكر",
"greet":"hello|hi there|good morning|hey bot|good evening|how are you|bonjour|salut|bonsoir|coucou|bonjour le bot|comment ça va|مرحبا|السلام عليكم|صباح الخير|أهلا|مساء الخير|كيف حالك",
"thanks":"thank you|thanks a lot|great thanks|bye|see you|that was helpful|merci|merci beaucoup|super merci|au revoir|à bientôt|c est très utile|شكرا|شكرا جزيلا|ممتاز شكرا|مع السلامة|إلى اللقاء|هذا مفيد"}
def clean(t):
    t=unicodedata.normalize("NFKD",str(t).lower())
    t="".join(c for c in t if not unicodedata.combining(c)).replace("ى","ي").replace("ة","ه").replace("ـ","")
    return " ".join(w[2:] if w.startswith("ال") and len(w)>4 else w for w in re.sub(r"[^\w]+"," ",t).split())
def make_data(df,seed=42):
    """Découpage par gabarit : les phrases de test ne sont jamais vues à l'entraînement."""
    rng=random.Random(seed); tr,te=[],[]
    for y,intent in enumerate(INTENTS):
        ph=T[intent].split("|")
        for i,p in enumerate(ph):
            lang=["name_en","name_fr","name_ar"][i//6]; test=i%6 in (1,4)
            for _ in range(5 if test else 40):
                (te if test else tr).append((p.replace("{f}",rng.choice(df[lang]).lower()),y))
    return tr,te
def train(df,seed=42):
    """Transfer learning : Transformer multilingue gelé + classifieur entraîné."""
    tr,te=make_data(df,seed); enc=SentenceTransformer(NAME)
    clf=LogisticRegression(C=10,max_iter=2000).fit(enc.encode([t for t,_ in tr]),[l for _,l in tr])
    pred=clf.predict(enc.encode([t for t,_ in te])).tolist()
    return enc,clf,[l for _,l in te],pred
def predict(enc,clf,text):
    p=clf.predict_proba(enc.encode([text.lower()]))[0]
    return INTENTS[int(clf.classes_[p.argmax()])],float(p.max())
def find_food(df,text):
    q=f" {clean(text)} "; best=(0,None)
    for i,r in df.iterrows():
        for col in ("name_en","name_fr","name_ar"):
            full=clean(r[col]); short=clean(str(r[col]).split("(")[0])
            for n,bonus in ((full,100),(short,0)):
                if n and re.search(rf" {re.escape(n)}(s|es)? ",q) and len(n)+bonus>best[0]: best=(len(n)+bonus,i)
    return None if best[1] is None else df.loc[best[1]]
