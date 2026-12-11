"""Capture one explicitly selected HTTP(S) URL. No redirects, cookies, proxy or subresources."""
import argparse, json, sys, urllib.request, urllib.error, re
from urllib.parse import urlsplit
from pathlib import Path
from datetime import datetime, timezone
MAX = 4 * 1024 * 1024
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl): return None

def validate_url(url):
    p=urlsplit(url)
    if p.scheme not in ('https','http') or not p.hostname or p.username is not None or p.password is not None or p.fragment or re.search(r'\s|[\x00-\x1f]',url):
        raise ValueError('http(s)のURLを指定してください。認証情報・フラグメントは不可。')
    if p.port is not None and p.port not in (80,443): raise ValueError('80/443以外のポートは対象外です。')
    return url

def capture(url):
    validate_url(url)
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    req=urllib.request.Request(url,headers={'User-Agent':'unravel-seo-release-diff/1.0','Accept':'text/html,application/xhtml+xml','Accept-Encoding':'identity'})
    try: response=opener.open(req,timeout=15)
    except urllib.error.HTTPError as e: response=e
    with response as r:
        status=r.code; headers=r.headers; html=None
        if status==200 and headers.get_content_type()=='text/html':
            if headers.get('Content-Encoding','identity').lower()!='identity':raise ValueError('圧縮応答は対象外です。')
            raw=r.read(MAX+1)
            if len(raw)>MAX:raise ValueError('HTMLが4 MiBを超えています。')
            # Declared encoding only; otherwise UTF-8, with no silent replacement.
            enc=headers.get_content_charset() or 'utf-8-sig'
            html=raw.decode(enc,errors='strict')
        return {'version':1,'url':url,'status':status,'captured_at':datetime.now(timezone.utc).isoformat(),'robots_headers':headers.get_all('X-Robots-Tag',[]),'location':headers.get('Location'), 'html':html}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('url');p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    try:
        if a.output.exists():raise ValueError('既存ファイルには上書きしません。')
        s=capture(a.url)
        with a.output.open('x',encoding='utf-8') as f:json.dump(s,f,ensure_ascii=False,indent=2)
        print(f'保存: {a.output} / HTTP {s["status"]} / HTML {"取得" if s["html"] is not None else "比較対象外"}')
    except (OSError,ValueError,LookupError,urllib.error.URLError) as e:p.exit(2,'取得・保存失敗: '+str(e)+'\n')
if __name__=='__main__':main()
