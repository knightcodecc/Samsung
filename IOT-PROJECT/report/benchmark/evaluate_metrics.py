#!/usr/bin/env python3
import csv
from datetime import datetime

def read_log(path):
    rows=[]
    with open(path,'r') as f:
        r=csv.DictReader(f)
        for row in r:
            rows.append({
                'ts':datetime.strptime(row['timestamp'],'%Y-%m-%d %H:%M:%S'),
                'motion':int(row['motion']),
                'distance':float(row['distance_cm']),
                'temp':float(row['temp_c']),
                'hum':float(row['hum_pct']),
                'gt':int(row['ground_truth_intrusion'])
            })
    return rows


def compute_metrics(rows, dist_threshold=50.0):
    preds=[]
    gts=[]
    for r in rows:
        pred = 1 if (r['motion']==1 and r['distance']<dist_threshold) else 0
        preds.append(pred)
        gts.append(r['gt'])

    TP=sum(1 for p,g in zip(preds,gts) if p==1 and g==1)
    TN=sum(1 for p,g in zip(preds,gts) if p==0 and g==0)
    FP=sum(1 for p,g in zip(preds,gts) if p==1 and g==0)
    FN=sum(1 for p,g in zip(preds,gts) if p==0 and g==1)

    precision = TP/(TP+FP) if (TP+FP)>0 else 0.0
    recall = TP/(TP+FN) if (TP+FN)>0 else 0.0
    f1 = 2*precision*recall/(precision+recall) if (precision+recall)>0 else 0.0
    tpr = recall
    fpr = FP/(FP+TN) if (FP+TN)>0 else 0.0

    # simple latency: for each GT=1 segment, find first pred=1 time after GT start
    latencies=[]
    i=0
    n=len(rows)
    while i<n:
        if rows[i]['gt']==1:
            start_ts=rows[i]['ts']
            # find end of GT event
            j=i
            while j<n and rows[j]['gt']==1:
                j+=1
            # find first pred=1 between i..j or after j until next few samples
            found=None
            for k in range(i, min(j+5,n)):
                pred = 1 if (rows[k]['motion']==1 and rows[k]['distance']<dist_threshold) else 0
                if pred==1:
                    found=rows[k]['ts']
                    break
            if found:
                lat=(found - start_ts).total_seconds()
                latencies.append(lat)
            i=j
        else:
            i+=1

    mean_latency = sum(latencies)/len(latencies) if latencies else None

    # DHT fail rate: none here so 0
    dht_fail_rate=0.0

    return {
        'TP':TP,'TN':TN,'FP':FP,'FN':FN,
        'precision':precision,'recall':recall,'f1':f1,'tpr':tpr,'fpr':fpr,
        'mean_latency':mean_latency,'dht_fail_rate':dht_fail_rate
    }

if __name__=='__main__':
    rows = read_log('sample_log.csv')
    metrics = compute_metrics(rows)
    print('Metrics:')
    for k,v in metrics.items():
        print(f'{k}: {v}')
    # write summary
    with open('metrics_summary.txt','w') as f:
        for k,v in metrics.items():
            f.write(f'{k},{v}\n')
    print('Wrote metrics_summary.txt')
