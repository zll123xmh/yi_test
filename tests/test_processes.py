import pytest

def test_create_process(client, admin_headers):
    payload = {
        "processCode": "PROC-TEST-001",
        "processName": "测试门诊流程",
        "category": "门诊流程",
        "version": "v1.0",
        "description": "单元测试用流程",
        "nodes": [
            {"nodeCode": "START", "nodeName": "开始", "nodeType": 1, "sortOrder": 0},
            {"nodeCode": "REG", "nodeName": "挂号", "nodeType": 2, "sortOrder": 1}
        ]
    }
    resp = client.post("/api/v1/processes", json=payload, headers=admin_headers)
    assert resp.status_code == 200
    pid = resp.json()["data"]
    assert isinstance(pid, int)

    # 查询详情
    resp2 = client.get(f"/api/v1/processes/{pid}", headers=admin_headers)
    assert resp2.status_code == 200
    data = resp2.json()["data"]
    assert data["processCode"] == "PROC-TEST-001"
    assert len(data["nodes"]) == 2

def test_publish_process(client, admin_headers):
    # 先创建
    payload = {
        "processCode": "PROC-TEST-002",
        "processName": "待发布流程",
        "category": "住院流程",
        "version": "v1.0",
        "nodes": []
    }
    create_resp = client.post("/api/v1/processes", json=payload, headers=admin_headers)
    pid = create_resp.json()["data"]
    # 发布
    resp = client.put(f"/api/v1/processes/{pid}/publish", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["data"] == True
    # 发布后不应允许修改
    resp2 = client.put(f"/api/v1/processes/{pid}", json=payload, headers=admin_headers)
    assert resp2.status_code == 422

def test_list_processes(client, admin_headers):
    resp = client.get("/api/v1/processes?pageNum=1&pageSize=10", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert "list" in data
    assert "total" in data

def test_delete_process(client, admin_headers):
    payload = {
        "processCode": "PROC-TEST-DEL",
        "processName": "待删除流程",
        "category": "药房流程",
        "version": "v1.0",
        "nodes": []
    }
    create_resp = client.post("/api/v1/processes", json=payload, headers=admin_headers)
    pid = create_resp.json()["data"]
    resp = client.delete(f"/api/v1/processes/{pid}", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["data"] == True
