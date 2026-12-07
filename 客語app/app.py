"""Hakka Go — 都會客家微學習 Web App."""
import os
import random
from datetime import datetime, timezone

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy

load_dotenv()
app = Flask(__name__)
raw_db_url = os.getenv("DATABASE_URL", "sqlite:///hakka.db")
if raw_db_url.startswith("postgres://"):
    raw_db_url = raw_db_url.replace("postgres://", "postgresql+psycopg://", 1)
elif raw_db_url.startswith("postgresql://") and "+psycopg" not in raw_db_url:
    raw_db_url = raw_db_url.replace("postgresql://", "postgresql+psycopg://", 1)
app.config.update(SQLALCHEMY_DATABASE_URI=raw_db_url, SQLALCHEMY_TRACK_MODIFICATIONS=False, JSON_AS_ASCII=False)
db = SQLAlchemy(app)

class Lesson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    scene = db.Column(db.String(80), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    duration = db.Column(db.String(20), default='3 分鐘')
    dialect = db.Column(db.String(20), nullable=False)
    hanzi = db.Column(db.String(200), nullable=False)
    pinyin = db.Column(db.String(200), nullable=False)
    translation = db.Column(db.String(200), nullable=False)
    audio_text = db.Column(db.String(200), nullable=False)
    icon = db.Column(db.String(20), default='🌿')
    color = db.Column(db.String(30), default='sage')

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    author = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(80), default='台北')
    content = db.Column(db.String(280), nullable=False)
    phrase = db.Column(db.String(50), default='')
    likes = db.Column(db.Integer, default=0)
    task_done = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

LESSONS = [
 dict(scene='返鄉問候',title='跟阿婆打聲招呼',duration='3 分鐘',dialect='四縣腔',hanzi='阿婆，好久無看著你咧！',pinyin='Aˊ poˇ, hoˋ giuˋ moˇ konˋ doˋ ngiˇ le!',translation='阿婆，好久沒看到您了！',audio_text='阿婆，好久無看著你咧！',icon='🏡',color='sage'),
 dict(scene='返鄉問候',title='關心阿婆食飽吂',duration='4 分鐘',dialect='海陸腔',hanzi='阿婆，食飽吂？身體好無？',pinyin='Aˇ poˇ, shidˋ bauˊ mangˇ? Shinˇ tiˊ hoˊ moˇ?',translation='阿婆，吃飽了嗎？身體好嗎？',audio_text='阿婆，食飽吂？身體好無？',icon='🍵',color='clay'),
 dict(scene='餐廳點菜',title='來碗熱騰騰个湯',duration='3 分鐘',dialect='四縣腔',hanzi='這碗湯幾多錢？',pinyin='Iaˇ vanˋ tongˊ giˋ doˊ cienˇ?',translation='這碗湯多少錢？',audio_text='這碗湯幾多錢？',icon='🍜',color='clay'),
 dict(scene='餐廳點菜',title='招呼大家一齊食',duration='4 分鐘',dialect='海陸腔',hanzi='大家共下食，正鬧熱！',pinyin='Taiˇ gaˋ kiungˇ haˊ shidˋ, zhangˇ nauˊ ngiedˋ!',translation='大家一起吃，才熱鬧！',audio_text='大家共下食，正鬧熱！',icon='🥢',color='sun'),
 dict(scene='職場同鄉',title='茶水間遇到同鄉',duration='5 分鐘',dialect='四縣腔',hanzi='你也係客家人哦？你哪位人？',pinyin='Ngiˇ iaˇ heˊ Hagˋ gaˊ nginˇ oˊ? Ngiˇ naiˋ vi nginˇ?',translation='你也是客家人喔？你是哪裡人？',audio_text='你也係客家人哦？你哪位人？',icon='☕',color='sage'),
 dict(scene='職場同鄉',title='約下班後食飯',duration='3 分鐘',dialect='海陸腔',hanzi='暗晡下班，來去食飯無？',pinyin='Amˇ buˋ haˊ banˋ, loiˇ hiˇ shidˋ ponˊ moˇ?',translation='今天下班後，要不要一起吃飯？',audio_text='暗晡下班，來去食飯無？',icon='🌆',color='sun'),
]
TASKS = ['今晚打電話用客語跟家人說一句「食飽吂」','去巷口買東西時，試著用客語說「承蒙」','傳訊息給同鄉朋友，約下次用客語聊天']
SEED_POSTS = [
 ('怡君','台北・內湖','今晚真的打給阿婆了！一開始有點卡，聽到她笑就覺得值得。','食飽吂',12,True),
 ('阿凱','新北・板橋','午休遇到同鄉同事，講了兩句客語，整個下午心情都很好 ☀️','共下',8,False),
 ('小敏','台北・中山','今天點餐練習先聽三遍，慢慢跟讀，原來我記得比想像中多。','承蒙',15,True),
]

def seed_data():
    if Lesson.query.count() == 0:
        db.session.add_all([Lesson(**item) for item in LESSONS])
    if Post.query.count() == 0:
        db.session.add_all([Post(author=a,location=l,content=c,phrase=p,likes=n,task_done=d) for a,l,c,p,n,d in SEED_POSTS])
    db.session.commit()

@app.get('/')
def home():
    return render_template('index.html')

@app.get('/api/lessons')
def get_lessons():
    dialect = request.args.get('dialect')
    query = Lesson.query
    if dialect in ('四縣腔','海陸腔'):
        query = query.filter_by(dialect=dialect)
    return jsonify([lesson_dict(x) for x in query.order_by(Lesson.id).all()])

def lesson_dict(x):
    return {k:getattr(x,k) for k in ('id','scene','title','duration','dialect','hanzi','pinyin','translation','audio_text','icon','color')}

@app.get('/api/task')
def get_task():
    today = datetime.now().strftime('%Y-%m-%d')
    idx = sum(map(ord, today)) % len(TASKS)
    return jsonify({'date':today,'text':TASKS[idx]})

@app.get('/api/posts')
def get_posts():
    return jsonify([post_dict(p) for p in Post.query.order_by(Post.id.desc()).all()])

def post_dict(p):
    return {'id':p.id,'author':p.author,'location':p.location,'content':p.content,'phrase':p.phrase,'likes':p.likes,'task_done':p.task_done,'created_at':p.created_at.isoformat() if p.created_at else ''}

@app.post('/api/posts')
def create_post():
    data = request.get_json(silent=True) or {}
    content = (data.get('content') or '').strip()
    if not content or len(content) > 280:
        return jsonify({'error':'請輸入 1–280 字的心得。'}), 400
    post = Post(author=(data.get('author') or '客語練習生')[:50],location=(data.get('location') or '台北')[:80],content=content,phrase=(data.get('phrase') or '')[:50],task_done=bool(data.get('task_done')))
    db.session.add(post); db.session.commit()
    return jsonify(post_dict(post)), 201

@app.post('/api/posts/<int:post_id>/like')
def like_post(post_id):
    post = db.session.get(Post, post_id)
    if not post: return jsonify({'error':'找不到這則打卡。'}), 404
    post.likes += 1; db.session.commit()
    return jsonify({'id':post.id,'likes':post.likes})

@app.post('/api/roleplay')
def roleplay():
    data = request.get_json(silent=True) or {}
    utterance = (data.get('utterance') or '').strip()
    dialect = data.get('dialect') if data.get('dialect') in ('四縣腔','海陸腔') else '四縣腔'
    if not utterance: return jsonify({'error':'請先說一句或輸入想練習的話。'}), 400
    advice = '這句話說得很有勇氣！試著把語尾放輕一些，會更像日常聊天。'
    conversion = '你可以試著說：「阿婆，好久無看著你咧！」'
    key = os.getenv('OPENAI_API_KEY')
    if key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=key)
            response = client.chat.completions.create(model=os.getenv('OPENAI_MODEL','gpt-4o-mini'),temperature=0.7,
             messages=[{'role':'system','content':f'你是親切的客語生活會話教練，服務都會客家上班族。使用{dialect}腔與繁體中文。針對學習者輸入，回覆簡短自然。請以 JSON 格式輸出 reply（客語回應）、advice（口語自然度建議）、conversion（若原句是華語，提供地道客語說法；否則提供更自然的客語版本）。避免聲稱拼音/發音一定準確。'}, {'role':'user','content':utterance}],response_format={'type':'json_object'})
            import json
            result = json.loads(response.choices[0].message.content)
            return jsonify({'mode':'ai','dialect':dialect,'reply':result.get('reply','𠊎知咧！'), 'advice':result.get('advice',advice),'conversion':result.get('conversion',conversion)})
        except Exception as exc:
            app.logger.warning('OpenAI roleplay failed; falling back to mock: %s', exc)
    replies = [{'match':'食飽','reply':'𠊎食飽咧！你呢？最近工作較忙無？','advice':'「食飽吂」是很自然的問候，尾音可以親切地上揚。','conversion':'「最近工作好忙喔」可以說：「最近頭路當悿無？」'}, {'match':'你好','reply':'你好！好久無同你講客話咧，真歡喜！','advice':'開口很自然，接下來可以加上一句關心對方近況。','conversion':'「最近好嗎？」可以說：「最近好無？」'}]
    found = next((r for r in replies if r['match'] in utterance), None)
    return jsonify({'mode':'mock','dialect':dialect,'reply':found['reply'] if found else '𠊎聽著咧！講客話毋使驚歹勢，慢慢講就好。','advice':found['advice'] if found else advice,'conversion':found['conversion'] if found else conversion})

with app.app_context():
    db.create_all()
    seed_data()

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG') == '1', port=int(os.getenv('PORT',5000)))
