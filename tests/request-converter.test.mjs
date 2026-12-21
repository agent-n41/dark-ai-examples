import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {runInNewContext} from 'node:vm';
const page=readFileSync(new URL('../request-converter.html',import.meta.url),'utf8');
const core=page.split('<script>')[1].split('const el=id=>')[0];
const {parse,render,copy,formats}=runInNewContext(core+';({parse:parseBody,render:renderBody,copy:example,formats})', {}, {timeout:3000});
const source=JSON.stringify(copy);
test('all three endpoints preserve the user message, instruction, model and token cap',()=>{
  const base=parse(source);
  for (const instruction of [base.instruction,undefined]) for(const prompt of [base.prompt,'A new line\n"quote" • €']){
    const reference={...base,prompt,instruction};
    for (const type of Object.keys(formats)) {
      const first=parse(JSON.stringify(render(reference,type)));
      for(const to of Object.keys(formats))assert.equal(JSON.stringify(parse(JSON.stringify(render(first,to)))),JSON.stringify(reference));
    }
  }
});
test('refuses unsupported or ambiguous requests',()=>{
  for(const body of [{...copy,stream:true},{...copy,tools:[]},{...copy,max_tokens:32769},{...copy,max_tokens:1.75},{...copy,max_completion_tokens:3},{...copy,messages:[]},{...copy,system:'second'}]){
    assert.throws(()=>parse(JSON.stringify(body)));
  }
  assert.throws(()=>parse('{"input":"bad","input":"a","model":"test","max_output_tokens":30}'));
});
test('offline page requests no resources and blocks connections',()=>{
  assert.match(page,/connect-src 'none'/);
  assert.doesNotMatch(page,/<(?:script|img|link)\b[^>]+(?:src|href)\s*=/i);
  assert.doesNotMatch(page,/\b(?:fetch|XMLHttpRequest|sendBeacon|localStorage|sessionStorage|WebSocket)\b/);
});
