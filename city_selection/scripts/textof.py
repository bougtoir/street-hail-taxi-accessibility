import gzip, html, re, sys
def textof(p):
    b = open(p, 'rb').read()
    if b[:2] == b'\x1f\x8b':
        b = gzip.decompress(b)
    t = b.decode('utf-8', 'ignore')
    t = re.sub(r'(?s)<script.*?</script>|<style.*?</style>', '', t)
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', t)))
if __name__ == '__main__':
    t = textof(sys.argv[1]); kw = sys.argv[2:] 
    if not kw: print(t[:4000])
    for k in kw:
        for m in list(re.finditer(k, t, re.I))[:4]:
            print('>>', t[max(0, m.start()-300):m.start()+500]); print()
