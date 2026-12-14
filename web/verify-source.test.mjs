import {spawnSync} from "node:child_process";
import assert from "node:assert/strict";
const repository="https://github.com/ometere123/concord-";
for(const [url,branch,context,allowed] of [
[repository,"main","production",true],
[repository+".git","main","production",true],
["git@github.com:ometere123/concord-.git","main","production",true],
[repository.slice(0,-1),"main","production",false],
[repository+"-","main","production",false],
[repository,"work","production",false],
[repository,"main","deploy-preview",false],
["","main","production",false]
]){
const run=spawnSync(process.execPath,["web/verify-source.mjs"],{env:{REPOSITORY_URL:url,BRANCH:branch,CONTEXT:context}});
assert.equal(run.status===0,allowed);
}
console.log("8 Netlify source checks passed");
