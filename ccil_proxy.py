from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.request, json, os

CCIL_URL = (
    'https://www.ccilindia.com/interbank-inr-interest-rate-swaps'
    '?p_p_id=CcilRealTimeMarketWatchMainPageAjax_CcilRealTimeMarketWatchMainPageAjaxPortlet_INSTANCE_qown'
    '&p_p_lifecycle=2&p_p_state=normal&p_p_mode=view'
    '&p_p_resource_id=mainReport&p_p_cacheability=cacheLevelPage'
)

TENORS = ['1M','2M','3M','6M','9M','1Y','2Y','3Y','4Y','5Y','7Y','10Y']

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.handle_request()

    def do_POST(self):
        self.handle_request()

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

    def handle_request(self):
        try:
            req = urllib.request.Request(CCIL_URL, method='POST',
                headers={
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'Referer': 'https://www.ccilindia.com/interbank-inr-interest-rate-swaps',
                    'User-Agent': 'Mozilla/5.0'
                })
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read())

            raw = data['resultMiborOis']
            if isinstance(raw, str):
                raw = json.loads(raw)

            rates = []
            for r in raw:
                if r['ismy_trad_mrty'] not in TENORS:
                    continue
                warr = float(r['ismy_drvt_warr'] or 0)
                prev = float(r['ismy_prev_lrrt'] or 0)
                rates.append({
                    'tenor':  r['ismy_trad_mrty'],
                    'warr':   warr if warr > 0 else prev,
                    'prev':   prev if prev > 0 else None,
                    'high':   float(r['ismy_drvt_high'] or 0) or None,
                    'low':    float(r['ismy_drvt_loww'] or 0) or None,
                    'vol':    float(r['ismy_drvt_volm'] or 0),
                    'trades': int(r['ismy_trad_cntt'] or 0),
                })

            body = json.dumps({'ok': True, 'rates': rates}).encode()

        except Exception as e:
            body = json.dumps({'ok': False, 'error': str(e)}).encode()

        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass

port = int(os.environ.get('PORT', 10000))
print('CCIL proxy running on port', port)
HTTPServer(('', port), Handler).serve_forever()
