import json
import sys
import harness


def restore_q5_best(action_name):
    folder = harness.ROOT/'q5'
    best = json.loads((folder/'LATEST_BEST.json').read_text())
    reference = json.loads((folder/best['files']['catalog']).read_text())
    index_map = lambda catalog: {item['index_name']:item['indexdef'] for item in catalog['indexes']}
    settings_map = lambda catalog: {item['name']:(item['setting'],item['unit']) for item in catalog['settings']}
    if index_map(harness.catalog()) != index_map(reference):
        harness.set_indexes('tpch_q5',action_name+'_clear_student_indexes',[])
    indexes = [item['indexdef'] for item in reference['indexes'] if item['index_name'].startswith('idx_2024201568_')]
    harness.stage('q5',action_name,indexes,best['files']['config'])
    live = harness.catalog()
    assert index_map(live) == index_map(reference)
    assert settings_map(live) == settings_map(reference)
    assert not any(item.get('pending_restart') for item in live['settings'])
    draft = harness.request('/api/manifest/refresh-from-local',{
        'query_id':'tpch_q5','rewrite_sql':(folder/best['files']['sql']).read_text(),
        'snapshot_json':json.dumps(live)})
    validation = harness.request('/api/manifest/validate',{'text':draft['text']})
    assert validation['valid']
    (folder/(action_name+'_catalog.json')).write_text(json.dumps(live,indent=2))
    (folder/(action_name+'_manifest.yaml')).write_text(draft['text'])
    (folder/(action_name+'_draft.json')).write_text(json.dumps(draft,indent=2))
    checks = {'current_local_query':'tpch_q5','score':best['official_score'],
              'catalog_and_22_settings_match_best':True,'signed_draft_valid':True}
    (folder/'RESTORATION.json').write_text(json.dumps(checks,indent=2))
    return checks

if __name__ == '__main__':
    print(json.dumps(restore_q5_best(sys.argv[1]),indent=2))
