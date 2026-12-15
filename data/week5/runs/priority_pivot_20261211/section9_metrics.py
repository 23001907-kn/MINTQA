import argparse,json,pathlib,sys
ROOT=pathlib.Path.cwd();sys.path.insert(0,str(ROOT))
from src.label_definition_metrics import question_accuracy,popularity_accuracy,updated_old_answer_rate,reliability,pairwise_spearman,sensitivity
P=ROOT/'data/week5/runs/priority_pivot_20261211'
def read(path):
 if not path:return []
 with pathlib.Path(path).open(encoding='utf8') as f:return [json.loads(x) for x in f if x.strip()]
def main():
 a=argparse.ArgumentParser();a.add_argument('--evaluations');a.add_argument('--reviews');a.add_argument('--popularity',default='data/week5/final_review_20261211/popularity_results.jsonl');a.add_argument('--output',default=str(P/'section9_measurements.json'));o=a.parse_args()
 ev=read(o.evaluations);reviews=read(o.reviews);pop=read(o.popularity);keys=['fact_pop_near_T1','vi_views_2024','vi_inlinks','sitelinks_T1','enwiki_views_2024'];pop=[r for r in pop if r.get('vi_views_12_months')]
 z={'inputs':{'evaluation_rows':len(ev),'review_rows':len(reviews),'popularity_fact_rows_after_12_month_filter':len(pop)},'popularity_accuracy':popularity_accuracy(ev),'old_new_accuracy':question_accuracy(ev),'updated_old_answer_rate':updated_old_answer_rate(ev),'threshold_and_definition_sensitivity':sensitivity(ev),'spearman_before':pairwise_spearman(pop,keys),'spearman_after_confirmed_bot_true_excluded':pairwise_spearman([r for r in pop if r.get('bot_stub')!='true'],keys),'human_review':reliability(reviews),'limitations':['Descriptive estimates, not significance tests or claims of monotonicity.','Bot unknown retained; absence of identified bot effect is not established.','Fact rows may share subjects.','Extreme-group membership must be supplied from correct historical data, not invented.','Section 9 still requires benchmark/model outputs and independently sampled human reviews.']}
 pathlib.Path(o.output).write_text(json.dumps(z,ensure_ascii=False,indent=2)+'\n',encoding='utf8');print(json.dumps({'input':z['inputs'],'accuracy_groups':len(z['old_new_accuracy']),'human_review':z['human_review']},ensure_ascii=False))
if __name__=='__main__':main()