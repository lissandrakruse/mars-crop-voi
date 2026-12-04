import json,os
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import pandas as pd
from success_model import estimate,ranking,SPECIES,ENDPOINTS
from scenario_model import scenario
from sweep_model import sweep
from transfer_model import transfer
from chemistry_comparison import compare
from crop22_comparison import compare_crop22
from lettuce_evidence import get_lettuce_evidence
ROOT=Path(__file__).parent
class Handler(BaseHTTPRequestHandler):
    def respond(self,body,kind='application/json',status=200):
        if not isinstance(body,bytes):body=json.dumps(body,allow_nan=False).encode()
        self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def do_GET(self):
        from urllib.parse import urlsplit
        self.path = urlsplit(self.path).path
        if self.path == '/index.html': self.path = '/'
        if self.path == '/favicon.ico':
            self.send_response(204); self.end_headers(); return
        if self.path=='/health':self.respond({'status':'ok','model':'pot-level-cultivation-success-v2'})
        elif self.path=='/api/lettuce-evidence':self.respond(get_lettuce_evidence())
        elif self.path=='/lettuce-evidence.js':self.respond((ROOT/'lettuce-evidence.js').read_bytes(),'text/javascript; charset=utf-8')
        elif self.path=='/api/crop22-comparison':self.respond(compare_crop22())
        elif self.path=='/crop22-comparison.js':self.respond((ROOT/'crop22-comparison.js').read_bytes(),'text/javascript; charset=utf-8')
        elif self.path=='/api/chemistry-comparison':self.respond(compare())
        elif self.path=='/chemistry-comparison.js':self.respond((ROOT/'chemistry-comparison.js').read_bytes(),'text/javascript; charset=utf-8')
        elif self.path=='/api/phoenix-reference':self.respond(json.loads((ROOT/'data/phoenix_reference.json').read_text()))
        elif self.path=='/phoenix.js':self.respond((ROOT/'phoenix.js').read_bytes(),'text/javascript; charset=utf-8')
        elif self.path=='/api/candidates':self.respond(json.loads((ROOT/'data/candidate_evidence.json').read_text()))
        elif self.path=='/api/crop-reference':
            crop=pd.read_csv(ROOT/'data/Crop_recommendation.csv')
            rows=[]
            for label,g in crop.groupby('label'):
                row={'crop':label}
                for f in ['N','P','K','temperature','humidity','ph','rainfall']:
                    row[f]={'min':float(g[f].min()),'median':float(g[f].median()),'max':float(g[f].max())}
                row['phoenix_ph_matching_rows']=int(g.ph.between(7.2,8.2).sum())
                row['dataset_rows']=len(g)
                rows.append(row)
            self.respond({'phoenix_ph':{'point':7.7,'reported_uncertainty':0.5,'screen_window':[7.2,8.2],'source':'https://pubmed.ncbi.nlm.nih.gov/19574385/','meaning':'One landing site and measurement method; not a global Mars soil distribution or confidence interval'},'rows':rows,'interpretation':'Observed terrestrial ranges, not physiological limits or Mars success probabilities','overlap_with_trial_crops':[]})
        elif self.path=='/api/options':self.respond({'species':SPECIES,'endpoints':{k:v[1] for k,v in ENDPOINTS.items()}})
        elif self.path=='/api/mars':
            m=pd.read_csv(ROOT/'data/ds01_2020je006536rr.csv',encoding='latin1')
            s=m[m.Strat_group.eq('Soil')][['Sol','Target','P2O5','K2O','Comments/Interpretation']].fillna('')
            self.respond({'source':'https://doi.org/10.17189/1519050','units':'Bulk oxide wt%; not plant-available nutrients','rows':s.to_dict('records')})
        elif self.path=='/':self.respond((ROOT/'index.html').read_bytes(),'text/html; charset=utf-8')
        else:self.respond({'error':'Not found'},status=404)
    def do_POST(self):
        if self.path == '/api/crop-solvers':
            try:
                from research.crop_conditional_lp import analyze
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=10000: raise ValueError('Invalid request size')
                p=json.loads(self.rfile.read(size))
                windows=p['windows']
                if not isinstance(windows,dict) or not 1<=len(windows)<=4: raise ValueError('Select 1–4 variables')
                results=[analyze(p['crop'],windows,m) for m in ('highs','highs-ds','highs-ipm')]
                self.respond({'results':results})
            except (ValueError,KeyError,TypeError,OverflowError) as e:
                self.respond({'error':str(e)},status=400)
            return

        if self.path not in ['/api/success','/api/scenario','/api/sweep','/api/transfer','/api/chemistry-comparison','/api/crop22-comparison','/api/lettuce-evidence']:self.respond({'error':'Not found'},status=404);return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=10000:raise ValueError('Invalid request size')
            p=json.loads(self.rfile.read(size))
            if not isinstance(p,dict):raise ValueError('Expected JSON object')
            if self.path=='/api/lettuce-evidence':
                if set(p)-{'sample'}:raise ValueError('Unknown lettuce evidence fields')
                self.respond(get_lettuce_evidence(**p));return
            if self.path=='/api/crop22-comparison':
                if set(p)-{'ece','sample','selections'}:raise ValueError('Unknown Crop22 comparison fields')
                self.respond(compare_crop22(**p));return
            if self.path=='/api/chemistry-comparison':
                if set(p)-{'ece','sample'}:raise ValueError('Unknown comparison fields')
                self.respond(compare(**p));return
            if self.path=='/api/transfer':
                allowed={'crop','temperature','ph','humidity','temperature_scale','ph_scale','humidity_scale','endpoint','minimum','successes','trials','reference_temperature','reference_ph','reference_humidity'}
                if set(p)-allowed:raise ValueError('Unknown transfer fields')
                self.respond(transfer(**p));return
            if self.path=='/api/sweep':
                if set(p)-{'ph','ph_tolerance'}:raise ValueError('Unknown sweep fields')
                self.respond(sweep(**p));return
            if self.path=='/api/scenario':
                allowed={'temperature','ph','humidity','temperature_tolerance','ph_tolerance','humidity_tolerance','budget'}
                if set(p)-allowed:raise ValueError('Unknown scenario fields')
                self.respond(scenario(**p));return
            minimum=float(p.get('minimum',3));mission_transfer=p.get('transfer')
            d=estimate(str(p.get('species','S. lycopersicum')),str(p.get('endpoint','alive50')),minimum,mission_transfer)
            d['crop_comparison']=ranking(d['endpoint'],d['minimum']);self.respond(d)
        except (ValueError,KeyError,TypeError,json.JSONDecodeError) as e:self.respond({'error':str(e)},status=400)
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','10000'))),Handler).serve_forever()


