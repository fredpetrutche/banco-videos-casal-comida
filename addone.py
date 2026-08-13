import http.cookiejar, urllib.request, json

CODE = "DbbcgPqpKUQ"
AB = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
mid = 0
for ch in CODE: mid = mid*64 + AB.index(ch)

CJ = "/Users/fredpetrutche/Documents/Claude Code/telegram-transcricao-video-instagram/cookies.txt"
jar = http.cookiejar.MozillaCookieJar(CJ); jar.load(ignore_discard=True, ignore_expires=True)
ig = {c.name: c.value for c in jar if "instagram" in c.domain}
H = {"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36",
     "X-IG-App-ID":"936619743392459","X-CSRFToken":ig.get("csrftoken",""),
     "Cookie":"; ".join(f"{k}={v}" for k,v in ig.items()),"Referer":"https://www.instagram.com/"}

url = f"https://www.instagram.com/api/v1/media/{mid}/info/"
d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30).read())
m = d["items"][0]
cap = (m.get("caption") or {}).get("text") or ""
rec = {"code": m.get("code"), "url": f"https://www.instagram.com/p/{m.get('code')}/",
       "autor": (m.get("user") or {}).get("username"), "autor_nome": (m.get("user") or {}).get("full_name"),
       "seguidores": (m.get("user") or {}).get("follower_count"),
       "is_video": bool(m.get("video_versions")), "duracao": m.get("video_duration"),
       "views": m.get("play_count") or m.get("view_count") or m.get("ig_play_count"),
       "likes": m.get("like_count"), "comentarios": m.get("comment_count"), "legenda": cap[:600],
       "thumb": ((m.get("image_versions2") or {}).get("candidates") or [{}])[0].get("url"),
       "taken_at": m.get("taken_at")}
print(json.dumps({k:v for k,v in rec.items() if k!="thumb"}, ensure_ascii=False, indent=1))

col = json.load(open("colecao.json"))
if any(x["code"] == rec["code"] for x in col):
    print("\nJA EXISTE na colecao")
else:
    col.append(rec); json.dump(col, open("colecao.json","w"), ensure_ascii=False, indent=1)
    print("\nADICIONADO. total agora:", len(col))
