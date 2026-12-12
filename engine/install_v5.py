"""Unified V5 runtime installer. Approved production adapters, explicit experimental assets.
No publication or credential changes. Fail on missing modules; record exact hashes.
"""
import hashlib,json,pathlib,subprocess,sys
root=pathlib.Path(sys.argv[1]).resolve()
cloud=pathlib.Path(__file__).resolve().parents[1]
mode=sys.argv[2] if len(sys.argv)>2 else 'production'
assert mode in ('production','preview')
def run(name):
 subprocess.run([sys.executable,str(cloud/name),str(root)],check=True)
run('human/apply_live_human.py')
run('human/install_shared_assets.py')
run('human/apply_compact_cta.py')
run('engine/apply_action_direction.py')
# Runtime provenance: copying an experimental module is not evidence of dispatch.
active=['engine/apply_action_direction.py','engine/story_action_review.py','human/live_cast_v3.py','human/apply_live_human.py','human/install_shared_assets.py','human/apply_compact_cta.py','human/scene_semantics.py','landscape/living_environment.py','landscape/village_scene.py','jungle/apply_shared_voice.py','jungle/post_render_review.py']
experimental=['human/human_walk_v2.py','human/palace_acting_preview.py','human/sugar_scene_direction.py','landscape/stream_scene.py','jungle/jungle_preview.py']
def hashes(names):
 return {n:hashlib.sha256((cloud/n).read_bytes()).hexdigest() for n in names}
manifest={'version':'unified-v5.0','mode':mode,'active_adapters':hashes(active),'experimental_assets':hashes(experimental),'coverage':{'human':'main and crowd dispatch, four cardinal views','environment':'clear daytime field and paddy; legacy geometry elsewhere','animals':'existing species-specific renderer; experimental jungle renderer not enabled','voice':'shared V4 configuration; audible accuracy not verified','supervision':'cast preflight and technical checks; visual review required'}}
(root/'unified_v5_manifest.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest))
