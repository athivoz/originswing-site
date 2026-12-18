import hashlib,json,re,sys
from bs4 import BeautifulSoup, NavigableString
def load(u):
    return open('/tmp/os/seo/pages/'+hashlib.md5(u.encode()).hexdigest()+'.html',errors='ignore').read()
def blocks(u):
    s=BeautifulSoup(load(u),'html.parser')
    root=s.select_one('#main-content') or s.body
    for t in root.select('script,style,noscript,form,iframe,svg,header,footer,nav,.et_pb_menu,#main-footer,.et-l--footer,.et-l--header,button'): t.decompose()
    out=[]
    for el in root.find_all(['h1','h2','h3','h4','p','li','blockquote','img','a']):
        if el.name=='a':
            cls=' '.join(el.get('class',[]))
            if 'et_pb_button' in cls or 'button' in cls:
                out.append(('btn',el.get_text(' ',strip=True),el.get('href','')))
            continue
        if el.name=='img':
            src=el.get('data-src') or el.get('src','')
            if src and 'wp-content' in src: out.append(('img',el.get('alt',''),src))
            continue
        if el.find_parent(['li']) and el.name!='li': continue
        if el.name=='p' and el.find_parent('blockquote'): continue
        # inner html with links kept
        html=''.join(str(c) for c in el.contents)
        html=re.sub(r'<(?!/?(a|strong|em|b|i|br)\b)[^>]+>','',html)
        html=re.sub(r'<a [^>]*?href="([^"]*)"[^>]*>',r'<a href="\1">',html)
        html=re.sub(r'\s+',' ',html).strip()
        if html: out.append((el.name,html))
    # dedupe consecutive
    d=[]
    for b in out:
        if not d or d[-1]!=b: d.append(b)
    return d
if __name__=='__main__':
    for b in blocks(sys.argv[1]): print(b[0].upper(), '|', b[1][:200], '|', b[2] if len(b)>2 else '')
