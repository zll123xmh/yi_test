import pytest

def test_create_test_case(client, admin_headers):
    # 先创建流程
    process_payload = {
        "processCode": "PROC-CASE-001",
        "processName": "用例关联流程",
        "category": "门诊流程",
        "version": "v1.0",
        "nodes": []
    }
    proc_resp = client.post("/api/v1/processes", json=process_payload, headers=admin_headers)
    process_id = proc_resp.json()["data"]

    case_payload = {
        "caseCode": "TC-001",
        "caseName": "挂号正常流程测试",
        "processId": process_id,
        "branchType": 1,
        "testType": 1,
        "priority": 0,
        "deptId": 1,
        "precondition": "患者信息已备案",
        "testSteps": '[{"stepNo":1,"action":"挂号","expected":"成功"}]',
        "dataRequirement": '["患者档案"]'
    }
    resp = client.post("/api/v1/test-cases", json=case_payload, headers=admin_headers)
    assert resp.status_code == 200
    case_id = resp.json()["data"]
    assert isinstance(case_id, int)

    # 查询
    resp2 = client.get(f"/api/v1/test-cases/{case_id}", headers=admin_headers)
    assert resp2.status_code == 200
    data = resp2.json()["data"]
    assert data["caseCode"] == "TC-001"
    assert data["processId"] == process_id

def test_duplicate_case_code(client, admin_headers):
    # 先创建流程
    process_payload = {
        "processCode": "PROC-CASE-002",
        "processName": "用例关联流程2",
        "category": "门诊流程",
        "version": "v1.0",
        "nodes": []
    }
    proc_resp = client.post("/api/v1/processes", json=process_payload, headers=admin_headers)
    process_id = proc_resp.json()["data"]

    case_payload = {
        "caseCode": "TC-DUP",
        "caseName": "重复编码测试",
        "processId": process_id,
        "branchType": 1,
        "testType": 1,
        "priority": 1,
        "deptId": 1
    }
    resp1 = client.post("/api/v1/test-cases", json=case_payload, headers=admin_headers)
    assert resp1.status_code == 200
    resp2 = client.post("/api/v1/test-cases", json=case_payload, headers=admin_headers)
    assert resp2.status_code == 409

def test_update_and_delete_case(client, admin_headers):
    process_payload = {
        "processCode": "PROC-CASE-003",
        "processName": "用例关联流程3",
        "category": "住院流程",
        "version": "v1.0",
        "nodes": []
    }
    proc_resp = client.post("/api/v1/processes", json=process_payload, headers=admin_headers)
    process_id = proc_resp.json()["data"]

    case_payload = {
        "caseCode": "TC-UPDATE",
        "caseName": "原始名称",
        "processId": process_id,
        "branchType": 1,
        "testType": 1,
        "priority": 2,
        "deptId": 2
    }
    create_resp = client.post("/api/v1/test-cases", json=case_payload, headers=admin_headers)
    case_id = create_resp.json()["data"]

    # 更新
    update_payload = case_payload.copy()
    update_payload["caseName"] = "更新后的名称"
    resp = client.put(f"/api/v1/test-cases/{case_id}", json=update_payload, headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["data"] == True

    # 删除
    resp2 = client.delete(f"/api/v1/test-cases/{case_id}", headers=admin_headers)
    assert resp2.status_code == 200
    assert resp2.json()["data"] == True

    # 再次查询应404
    resp3 = client.get(f"/api/v1/test-cases/{case_id}", headers=admin_headers)
    assert resp3.status_code == 404

def test_list_cases_with_filter(client, admin_headers):
    resp = client.get("/api/v1/test-cases?pageNum=1&pageSize=10&branchType=1", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "list" in data
