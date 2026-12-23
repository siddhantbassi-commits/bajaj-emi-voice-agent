"""Download a voice call's recording. Usage: python3 scripts/recording.py EXECUTION_ID OUT_FILE"""
import sys, urllib.error, urllib.request, common
class Stop(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None          # the storage link must not receive our Bolna key
req = urllib.request.Request("https://api.bolna.ai/recordings/call/" + sys.argv[1], headers={"Authorization": "Bearer " + common.env()["BOLNA_API_KEY"]})
try: d = urllib.request.build_opener(Stop).open(req, timeout=40).read()
except urllib.error.HTTPError as x:
    if x.code not in (301, 302, 303, 307, 308): raise
    d = urllib.request.urlopen(x.headers["Location"], timeout=60).read()
open(sys.argv[2], "wb").write(d); print(len(d), "bytes")
