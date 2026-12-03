import test from 'node:test';
import assert from 'node:assert/strict';
import {mailboxProfilePayload} from '../src/settings-definition.js';
import {renderSettingsCenter,renderSettingsDialog} from '../src/settings-center.js';

const profile={sender:'fixture@example.test',smtp_host:'smtp.example.test',imap_host:'imap.example.test',smtp_tls:'implicit',username:'fictional-account',password_env:'SAQR_MAILBOX_TEST_PASSWORD',inbox_folder:'INBOX',sent_folder:'Sent',send_cost_aed:'0.00000000000000001',read_cost_aed:'0.00002',timeout_seconds:'10',max_message_bytes:'2048'};
const admin={permissions:['config:draft','release:activate','data:approve'],configurations:[],integrations:{mailbox:{provider:'sandbox',enabled:false,active:false,releases:[{id:'one',status:'current',profile,expires_at:'2099-12-31T12:00:00Z'}]}}};

test('mail setup retains exact fee strings and derives only the approved TLS ports',()=>{
  const parsed=mailboxProfilePayload(profile);
  assert.equal(parsed.send_cost_aed,'0.00000000000000001');assert.equal(parsed.smtp_port,465);assert.equal(parsed.imap_port,993);
  assert.equal(parsed.max_message_bytes,2048);assert.equal(parsed.timeout_seconds,10);
  assert.equal(mailboxProfilePayload({...profile,smtp_tls:'starttls'}).smtp_port,587);
  assert.equal(parsed.password_env,'SAQR_MAILBOX_TEST_PASSWORD');assert.equal(Object.hasOwn(parsed,'password'),false);
});

test('mail profile review asks for explicit rights and only a secret reference',()=>{
  const html=renderSettingsDialog('mailbox-release',{administration:admin,draft:profile});
  assert.match(html,/value="implicit" selected/);assert.match(html,/name="terms_and_source_rights_confirmed" required/);
  assert.match(html,/name="password_env"/);assert.doesNotMatch(html,/type="password"|name="password"/);
  assert.match(html,/Review mail profile/);assert.match(html,/connects to the account or sends mail/);
  const disabled=renderSettingsDialog('mailbox-configuration',{administration:admin});
  assert.match(disabled,/value="" selected>Sandbox/);assert.doesNotMatch(disabled,/name="release_id"[^>]*required/);
});

test('mail setup preparation and revocation respect each native responsibility',()=>{
  const render=administration=>renderSettingsCenter({section:'integrations',roles:['workspace_admin'],administration});
  assert.match(render(admin),/data-settings-action="mailbox-release"/);assert.match(render(admin),/data-settings-action="mailbox-revoke"/);
  const limited=render({...admin,permissions:['config:draft']});
  assert.doesNotMatch(limited,/data-settings-action="mailbox-release"|data-settings-action="mailbox-revoke"/);
  assert.match(limited,/data-settings-action="mailbox-configuration"/);
});
