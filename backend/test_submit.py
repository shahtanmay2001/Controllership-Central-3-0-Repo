import requests

# Login
login = requests.post('http://localhost:8000/api/v1/login', json={'email':'aakarshkurup@eaton.com','password':'password123'})
print(f'Login: {login.status_code}')
login_data = login.json()
token = login_data.get('data', {}).get('tokens', {}).get('access_token') if 'data' in login_data else None
if not token:
    # Try alternate response structure
    token = login_data.get('access_token')
if not token:
    print('Login response:', login.json())
    exit(1)
headers = {'Authorization': f'Bearer {token}'}

# Test employee update request
data = {
    'entity_type': 'employees',
    'request_type': 'Update',
    'priority': 'Normal',
    'reason': 'Test update request from script',
    'record_id': '1',
    'record_code': 'E001',
    'fields_to_update': '["employee_name"]',
    'current_value': 'Old Name',
    'expected_value': 'New Name',
}
resp = requests.post('http://localhost:8000/api/v1/master-data/employee/request-update', data=data, headers=headers)
print(f'Employee: {resp.status_code} - {resp.json()}')

# Test site add new
data2 = {
    'entity_type': 'sites',
    'request_type': 'New',
    'priority': 'High',
    'reason': 'Need to add new site for expansion',
    'new_record_data': '{"site_code":"SITE999","site_name":"Test Site"}',
}
resp2 = requests.post('http://localhost:8000/api/v1/master-data/site/request-update', data=data2, headers=headers)
print(f'Site: {resp2.status_code} - {resp2.json()}')

# Test control delete
data3 = {
    'entity_type': 'controls',
    'request_type': 'Delete',
    'priority': 'Normal',
    'reason': 'Control no longer applicable',
    'record_id': '5',
    'record_code': 'CTRL00005',
}
resp3 = requests.post('http://localhost:8000/api/v1/master-data/control/request-update', data=data3, headers=headers)
print(f'Control: {resp3.status_code} - {resp3.json()}')
