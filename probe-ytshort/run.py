import json,urllib.request,urllib.parse
UA={'User-Agent':'photo-license-check/1.0'}
F={'eli-warmups':'File:Eli Manning is back to pass in warm ups..jpg','eli-mvp':'File:Eli MVP! (2244746067).jpg','eli-trophy':'File:Eli (2244762035).jpg','eli-rally':'File:Eli Manning at rally after Super Bowl XLII.jpg','hof':'File:Pro Football Hall of Fame (23945852607).jpg','bust':'File:Barry Sanders HOF bust.jpg','eli46':'File:Eli Manning throws the ball (6837595835).jpg','eli-clip':'File:Eli Manning with clipboard.jpg'}
out={}
for k,t in F.items():
    try:
        u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',titles=t,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=1600))
        d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA)))
        i=list(d['query']['pages'].values())[0]['imageinfo'][0];m=i['extmetadata']
        out[k]={x:m.get(x,{}).get('value','')[:200] for x in('LicenseShortName','LicenseUrl','Artist','DateTimeOriginal','ImageDescription')}|{'page':i['descriptionurl'],'w':i['width'],'h':i['height']}
        open(f'probe-ytshort/{k}.jpg','wb').write(urllib.request.urlopen(urllib.request.Request(i.get('thumburl') or i['url'],headers=UA)).read())
    except Exception as e: out[k]={'err':repr(e)}
json.dump(out,open('probe-ytshort/out.json','w'),indent=1)
