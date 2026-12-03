"""Mail profile preparation preserves native responsibilities and CSRF."""
from datetime import UTC,datetime,timedelta
from test_settings_center import client_for,sign_in

PROFILE=dict(smtp_host="smtp.example.test",smtp_tls="starttls",smtp_port=587,imap_host="imap.example.test",sender="buyer@example.test",username="fictional-mail-account",password_env="SAQR_MAILBOX_TEST_PASSWORD",inbox_folder="INBOX",sent_folder="Sent",send_cost_aed="0",read_cost_aed="0")

def test_mail_profile_preparation_preserves_native_roles_and_csrf(tmp_path):
    with client_for(tmp_path) as client:
        principal,csrf=sign_in(client,'profile-admin','workspace_admin')
        headers={'X-CSRF-Token':csrf}
        assert client.post('/api/settings/mailbox/preview',json=PROFILE,headers=headers).status_code==200
        preview=client.post('/api/settings/mailbox/preview',json=PROFILE,headers=headers).json()
        payload=dict(request_key='roles-profile',profile=preview['profile'],expected_binding=preview['binding'],expires_at=(datetime.now(UTC)+timedelta(hours=1)).isoformat(),reason='Fictional terms and current source rights reviewed solely for this offline permission test.',terms_and_source_rights_confirmed=True)
        assert client.post('/api/settings/mailbox/releases',json=payload,headers=headers).status_code==403
        client.app.state.access.assign_role(principal,'release_owner',assigned_by=principal)
        assert client.post('/api/settings/mailbox/releases',json=payload,headers=headers).status_code==403
        client.app.state.access.assign_role(principal,'data_owner',assigned_by=principal)
        assert client.post('/api/settings/mailbox/releases',json=payload).status_code==403
        assert client.post('/api/settings/mailbox/releases',json=payload,headers=headers).status_code==201
        client.app.state.access.remove_role(principal,'data_owner')
        snapshot=client.get('/api/settings/administration').json()
        assert snapshot['integrations']['mailbox']['releases'][0]['status']=='blocked'
