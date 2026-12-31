
<div align="center">

# Vision – AI 기반 컨베이어벨트 이물 검출 및  통합 관제 플랫폼 · Jetson 추론과 Raspberry Pi IoT

### Industrial Vision AI & Edge Intelligence Platform

**산업용 카메라 기반 이물 검출 · 작업자 안전관리 · 실시간 데이터 분석 및 통합 관제 플랫폼**

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![YOLO11](https://img.shields.io/badge/YOLO11-111F68?style=flat-square)
![ONNX](https://img.shields.io/badge/ONNX-005CED?style=flat-square&logo=onnx&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=flat-square&logo=django&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat-square&logo=redis&logoColor=white)
![Celery](https://img.shields.io/badge/Celery-37814A?style=flat-square&logo=celery&logoColor=white)

![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?style=flat-square&logo=kubernetes&logoColor=white)
![AWS](https://img.shields.io/badge/AWS_EC2-FF9900?style=flat-square)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=flat-square&logo=githubactions&logoColor=white)
![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?style=flat-square&logo=prometheus&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-F46800?style=flat-square&logo=grafana&logoColor=white)
![Jetson](https://img.shields.io/badge/NVIDIA_Jetson-76B900?style=flat-square&logo=nvidia&logoColor=white)
![Raspberry Pi](https://img.shields.io/badge/Raspberry_Pi-A22846?style=flat-square&logo=raspberrypi&logoColor=white)

**Vision AI · Edge Computing · Data Engineering · MLOps · Smart Factory**

</div>

---

## 01. Project Overview

제조 현장의 품질검사 자동화와 작업자 안전관리를 위한
Vision AI 기반 산업용 통합 관제 플랫폼입니다.

산업용 카메라에서 수집한 조각배추 이미지를 기반으로
YOLO11 객체 검출 모델을 활용하여 이물을 식별하고,
검사 결과를 정상(OK)과 불량(NG)으로 분류합니다.

AI 모델 개발부터 비동기 추론 서비스, Edge AI 장비 연동,
데이터 레이크하우스, 운영 대시보드, 컨테이너 오케스트레이션,
클라우드 배포 및 시스템 모니터링까지 연결하는
End-to-End AI 시스템을 구축합니다.

| 구분 | 내용 |
|---|---|
| Project | KIMCHI VISION AI |
| Domain | Smart Factory · Food Manufacturing |
| Type | Industrial AI Inspection & Monitoring |
| AI Model | YOLO11 Object Detection |
| Edge Device | NVIDIA Jetson Orin Nano Super |
| Camera | Daheng Industrial Camera |
| IoT | Raspberry Pi |
| Development | Windows · WSL2 Ubuntu |
| Deployment | Docker · Kubernetes · AWS EC2 |

---

## 02. System Architecture

<div align="center">
  <img src="docs/images/architecture/edge_ai_architecture.png" width="100%" alt="Industrial Vision AI Edge Architecture"/>
</div>

### Architecture Design

- Local PC: 이미지 수집 및 저장, 웹 서비스, 데이터 관리
- Jetson: ONNX Runtime 기반 경량 AI 추론
- Raspberry Pi: 검사 결과 및 설비 상태 표시
- AWS EC2: 독립적인 원격 AI 추론 서비스
- Kubernetes: 서비스 배포, 확장 및 장애 복구
- Prometheus / Grafana: 시스템 상태 및 성능 모니터링

### End-to-End Data Flow

```mermaid
flowchart TB
    subgraph LOCAL["Local PC - Windows / WSL2"]
        CAM["Daheng Industrial Camera"]
        CAP["Windows Python Camera Agent"]
        IMG[("Local JPEG Storage")]

        subgraph K8S["Kubernetes / Minikube"]
            DJ["Django / DRF"]
            RD[("Redis Task Queue")]
            WK["Celery Worker"]
            DB[("PostgreSQL")]
            MEDIA[("Shared Image Storage")]
            PROM["Prometheus"]
            GRAF["Grafana"]
        end

        UI["Inspection Web UI"]
        LAKE["Lakehouse - JSONL / Parquet"]
        MART[("Data Mart")]
        DASH["KPI Dashboard"]

        CAM --> CAP
        CAP --> IMG
        CAP -->|"HTTP POST / JPEG"| DJ
        DJ -->|"Image Storage"| MEDIA
        DJ -->|"Job ID"| RD
        RD --> WK
        MEDIA -->|"Read Image"| WK
        WK -->|"Inspection Result"| DB
        DB --> DJ
        DJ --> UI
        DB --> LAKE
        LAKE --> MART
        MART --> DASH
        PROM --> GRAF
        DJ -.-> PROM
        WK -.-> PROM
    end

    subgraph EDGE["Edge AI - NVIDIA Jetson"]
        FAST["FastAPI"]
        ONNX["ONNX Runtime"]
        MODEL["YOLO11 ONNX Model"]
        FAST --> ONNX
        MODEL --> ONNX
        ONNX --> FAST
    end

    subgraph CLOUD["AWS Cloud"]
        EC2["EC2 - FastAPI / ONNX Runtime"]
    end

    subgraph IOT["IoT Device"]
        PI["Raspberry Pi"]
        SIGNAL["OK / NG Signal"]
        PI --> SIGNAL
    end

    WK -->|"HTTP POST / JPEG"| FAST
    FAST -->|"JSON Result"| WK
    WK -.->|"Alternative AI Endpoint"| EC2
    EC2 -.->|"JSON Result"| WK
    DJ -->|"REST API"| PI
    FAST -.->|"/metrics"| PROM
    GRAF --> ALERT["Discord Alert"]
```

> Jetson과 AWS EC2는 독립적인 AI Serving 대상으로 구성하며,
> Worker의 AI 서비스 주소를 변경하여 연동할 수 있습니다.
> 외부 추론 서버의 메트릭 수집은 별도의 네트워크 및 수집 대상 설정이 필요합니다.

---

## 03. Core Features

| Feature | Description |
|---|---|
| Vision AI | YOLO11 기반 조각배추 이물 객체 검출 |
| Data Quality | 라벨링 도구, 데이터 검증 및 데이터셋 관리 |
| Model Optimization | PyTorch 모델의 ONNX 변환 및 경량 추론 |
| Industrial Camera | Daheng 카메라 이미지 수집 및 HTTP 전송 |
| Edge AI | Jetson 기반 독립 AI 추론 서비스 |
| Async Processing | Redis · Celery 기반 비동기 검사 |
| Inspection Management | 검사 ID, 판정, 검출 상세 및 이력 관리 |
| Industrial Safety | 관절 좌표 기반 작업자 쓰러짐 판정 및 라인 제어 로직 |
| IoT Integration | Raspberry Pi 기반 검사 결과 신호등 표시 |
| Data Engineering | Lakehouse 및 Data Mart 기반 데이터 처리 |
| Analytics | 일별 검사량, 불량률, 이물 유형별 통계 |
| Monitoring | Prometheus · Grafana 기반 성능 및 장애 모니터링 |
| DevOps | Docker · Kubernetes · GitHub Actions · EC2 |

---

## 04. Technology Stack

| Layer | Technologies |
|---|---|
| AI / Computer Vision | YOLO11, PyTorch, Ultralytics, OpenCV |
| Model Serving | ONNX Runtime, FastAPI, Uvicorn |
| Backend | Python, Django, Django REST Framework |
| Frontend | HTML, CSS, JavaScript, Axios |
| Authentication | JWT, SimpleJWT |
| Database | PostgreSQL |
| Message Broker | Redis |
| Task Processing | Celery Worker, Celery Beat |
| Data Engineering | JSONL, Parquet, Lakehouse, Data Mart |
| Edge Computing | NVIDIA Jetson Orin Nano Super |
| Industrial Camera | Daheng Galaxy SDK, gxipy |
| IoT | Raspberry Pi, REST API |
| Container | Docker, Docker Compose |
| Orchestration | Kubernetes, Minikube, HPA |
| Cloud | AWS EC2 |
| CI/CD | GitHub Actions, Shell Script |
| Observability | Prometheus, Grafana, Discord |
| Development Tools | uv, Git, GitHub, VS Code, WSL2 |

---

## 05. AI Model Development

### Computer Vision Pipeline

```mermaid
flowchart LR
    A["Image Collection"] --> B["Data Labeling"]
    B --> C["Data Quality Audit"]
    C --> D["Dataset Split"]
    D --> E["Data Augmentation"]
    E --> F["YOLO11 Training"]
    F --> G["Model Evaluation"]
    G --> H["Best Model Selection"]
    H --> I["ONNX Export"]
    I --> J["Edge AI Serving"]
```

| Stage | Description |
|---|---|
| Data Collection | 산업 현장 기반 조각배추 이미지 수집 |
| Labeling | Bounding Box 기반 객체 라벨링 |
| Data Validation | 클래스, 좌표, 이미지 및 라벨 품질 검증 |
| Dataset Split | Train / Validation / Test 분리 |
| Augmentation | HSV 및 Copy-Paste 기반 데이터 증강 |
| Training | YOLO11 기반 객체 검출 모델 학습 |
| Evaluation | Precision, Recall, mAP, Confusion Matrix |
| Optimization | 최종 모델 선정 및 ONNX 변환 |

### Model Evaluation

<table>
  <tr>
    <td align="center">
      <b>Baseline Model</b><br/>
      <img src="AI/detection-model/reports/figures/baseline_confusion_matrix.png" width="100%"/>
    </td>
    <td align="center">
      <b>Improved Model</b><br/>
      <img src="AI/detection-model/reports/figures/exp001_confusion_matrix.png" width="100%"/>
    </td>
  </tr>
  <tr>
    <td align="center">
      <b>Final Test</b><br/>
      <img src="AI/detection-model/reports/figures/final_test_confusion_matrix.png" width="100%"/>
    </td>
    <td align="center">
      <b>Precision-Recall Curve</b><br/>
      <img src="AI/detection-model/reports/figures/final_test_pr_curve.png" width="100%"/>
    </td>
  </tr>
</table>

- [AI Detection Model](AI/detection-model/)
- [Model Evaluation Reports](AI/detection-model/reports/)
- [Data Labeling & QA Tool](AI/labeling-qa-tool/)

---

## 06. Edge AI & Industrial Equipment

### Lightweight Model Serving

```text
Local PC
PyTorch + YOLO11 best.pt
        ↓
ONNX Model Export
        ↓
ONNX Model Deployment
        ↓
Jetson / AWS EC2
FastAPI + ONNX Runtime
        ↓
JSON Inference Result
```

AI 모델 학습 환경과 운영 추론 환경을 분리하여
Edge Device의 저장 공간 및 실행 환경 부담을 줄입니다.

| Component | Responsibility |
|---|---|
| Daheng Camera | 산업용 이미지 촬영 |
| Windows Python | 카메라 제어, JPEG 저장 및 전송 |
| Django / DRF | 검사 접수, 검사 ID 및 데이터 관리 |
| Redis | 비동기 작업 대기열 |
| Celery Worker | 이미지 전달 및 추론 결과 처리 |
| Jetson | ONNX Runtime 기반 AI 추론 |
| PostgreSQL | 검사 결과 및 검출 상세 저장 |
| Raspberry Pi | 검사 결과 및 설비 상태 표시 |

### Storage Strategy

| Data | Storage | Strategy |
|---|---|---|
| Original JPEG | Local PC | 원본 이미지 보관 |
| Inspection Image | Shared Storage | Django와 Worker 간 이미지 접근 |
| Task Message | Redis | 비동기 작업 관리 |
| ONNX Model | Jetson / EC2 | 추론용 모델 저장 |
| Inference Image | Jetson RAM | 추론 후 미보관 가능 |
| Inspection Result | PostgreSQL | 검사 결과 및 이력 저장 |
| Analytics Data | Lakehouse / Data Mart | 분석 및 통계 활용 |

---

## 07. Data Engineering & Analytics

운영 데이터와 분석 데이터를 분리하여
제조 품질 데이터를 체계적으로 관리합니다.

```mermaid
flowchart LR
    A["Inspection Event"] --> B[("PostgreSQL")]
    B --> C["Bronze - Raw JSONL"]
    C --> D["Silver - Parquet"]
    D --> E["Gold - Data Mart"]
    E --> F["KPI Dashboard"]
```

| Layer | Purpose |
|---|---|
| Operational DB | 검사 요청, 결과, 검출 상세, 사용자 관리 |
| Bronze | 원본 검사 이벤트 보존 |
| Silver | 정제 및 표준화된 분석 데이터 |
| Gold | 일별 검사 및 이물 유형별 집계 |
| Dashboard | 품질관리 KPI 및 통계 시각화 |

### Key Performance Indicators

- Total Inspection Count
- OK / NG Count
- Defect Rate
- Defect Class Distribution
- Daily Inspection Trend
- AI Inference Latency
- Inspection Failure Rate

---

## 08. Application Screens

<table>
  <tr>
    <td align="center">
      <b>AI Inspection</b><br/>
      <img src="docs/images/screens/scr-01_main.png" width="100%"/>
    </td>
    <td align="center">
      <b>Inspection History</b><br/>
      <img src="docs/images/screens/scr-02_history.png" width="100%"/>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <b>Quality Analytics Dashboard</b><br/>
      <img src="docs/images/screens/scr-03_dashboard.png" width="85%"/>
    </td>
  </tr>
</table>

---

## 09. Monitoring & Observability

Prometheus와 Grafana를 활용하여 AI 서비스와
비동기 처리 파이프라인의 운영 상태를 분석합니다.

| Metric | Monitoring Target |
|---|---|
| Request Rate | API 요청량 |
| Inference Latency | AI 추론 소요 시간 |
| End-to-End Latency | 검사 접수부터 완료까지 소요 시간 |
| Failure Rate | 검사 실패율 |
| CPU / Memory | 시스템 자원 사용량 |
| Service Availability | 서비스 정상 동작 여부 |
| Pod Replicas | Kubernetes 확장 상태 |
| Safety Events | 작업자 안전 이벤트 및 라인 상태 |

<table>
  <tr>
    <td align="center">
      <b>Grafana Monitoring</b><br/>
      <img src="docs/images/monitoring/MON-B-01_dashboard.png" width="100%"/>
    </td>
    <td align="center">
      <b>Failure & Recovery</b><br/>
      <img src="docs/images/monitoring/MON-D-02_dashboard.png" width="100%"/>
    </td>
  </tr>
</table>

### Monitoring Scenarios

| Scenario | Validation |
|---|---|
| S1 | 연속 검사 요청 및 처리량 분석 |
| S2 | AI 서버 장애 및 복구 검증 |
| S3 | 카메라 재연결 후 요청 집중 처리 |
| S4 | 작업자 쓰러짐 판정 및 라인 정지 로직 |

---

## 10. Kubernetes & CI/CD

### Kubernetes Deployment

```mermaid
flowchart TB
    U["Client"] --> S["Django Service"]
    S --> D["Django Pod"]
    D --> R["Redis Pod"]
    R --> W["Celery Worker Pod"]
    W --> A["FastAPI Service"]
    A --> A1["AI Pod 1"]
    A --> A2["AI Pod 2"]
    W --> DB["PostgreSQL Pod"]
    H["HPA"] -.-> A1
    H -.-> A2
    P["Prometheus"] --> G["Grafana"]
    A1 -.-> P
    A2 -.-> P
    W -.-> P
```

- Deployment 기반 서비스 관리
- Service 기반 내부 네트워크 구성
- Persistent Volume 기반 데이터 보존
- HPA 기반 AI Pod 자동 확장
- Pod 장애 발생 시 자동 복구
- Prometheus 기반 서비스 모니터링

<table>
  <tr>
    <td align="center">
      <b>Kubernetes Dashboard</b><br/>
      <img src="docs/images/kubernetes/scaling/K8S-S1-04_k8s_dashboard.png" width="100%"/>
    </td>
    <td align="center">
      <b>HPA Auto Scaling</b><br/>
      <img src="docs/images/kubernetes/scaling/K8S-H-06_replicas_2.png" width="100%"/>
    </td>
  </tr>
</table>

> HPA 실험은 Kubernetes 내부 AI Pod를 대상으로 수행합니다.
> 외부 Jetson 장비는 Kubernetes HPA에 의해 자동 확장되지 않습니다.

### CI/CD Pipeline

```mermaid
flowchart LR
    A["Git Push"] --> B["GitHub Actions"]
    B --> C["Docker Build"]
    C --> D["AI Inference Test"]
    D --> E["Validated Artifact"]
    E --> F["EC2 Deployment"]
    F --> G["Health Check"]
    G --> H["Remote AI Serving"]
```

- [GitHub Actions Workflow](.github/workflows/)
- [Kubernetes Configuration](deploy/k8s/)
- [EC2 Deployment Scripts](deploy/ec2/)

---

## 11. Performance & Validation

| Metric | Before | After | Improvement |
|---|---:|---:|---:|
| API 초기 응답시간 | 2,166 ms | 28 ms | 98.7% 감소 |
| AI Docker 이미지 | 4.37 GB | 1.24 GB | 71.6% 감소 |
| 30장 평균 검사 완료시간 | 43.4 sec | 26.6 sec | 38.7% 감소 |
| AI Pod 복구 | - | 6.6 sec | 자동 복구 확인 |
| Backend 자동 테스트 | - | 161 Tests | 전체 통과 |

### Engineering Results

- 비동기 검사 구조를 통한 사용자 응답시간 개선
- ONNX 변환을 통한 AI 서버 이미지 경량화
- AI Pod 확장을 통한 검사 처리시간 개선
- Kubernetes HPA 기반 자동 확장 검증
- 서비스 장애 발생 및 복구 시나리오 검증
- EC2 기반 독립 AI 서버 배포 검증
- Grafana 및 Discord 기반 장애 알림 구성

> 위 수치는 프로젝트의 기존 실험 기록을 기준으로 작성했습니다.
> API 초기 응답시간과 실제 AI 추론 완료시간은 서로 다른 지표입니다.
> Pod 복구시간은 단일 실험 측정값이며,
> 전체 성능은 하드웨어 및 테스트 조건에 따라 달라질 수 있습니다.

---

## 12. Repository Structure

```text
subject13_ai_platform/
├── .github/workflows/       # GitHub Actions CI
├── AI/
│   ├── detection-model/     # AI 학습 및 성능 평가
│   └── labeling-qa-tool/    # 데이터 라벨링 및 품질 검증
├── ai_service/              # FastAPI / ONNX Runtime
├── backend/
│   ├── accounts/            # 사용자 및 JWT 인증
│   ├── inspections/         # 검사 및 비동기 작업
│   ├── ai_gateway/          # AI 서버 연동
│   ├── camera/              # 카메라 연동
│   ├── dashboard/           # Lakehouse / Data Mart
│   ├── safety/              # 작업자 안전관리
│   ├── templates/           # 웹 UI
│   └── static/              # CSS / JavaScript
├── deploy/
│   ├── ec2/                 # AWS 배포
│   └── k8s/                 # Kubernetes 설정
├── monitoring/
│   ├── grafana/             # 모니터링 대시보드
│   └── prometheus.yml       # 메트릭 수집
├── scripts/                 # 모델 변환 및 시스템 실험
├── ci/                      # CI 검증 코드
├── docs/                    # 설계 및 기술 보고서
├── compose.yaml
├── compose.override.yaml
├── .env.example
└── README.md
```

---

## 13. Getting Started

### Prerequisites

- Python
- Docker & Docker Compose
- Git
- ONNX Model
- Minikube / kubectl (Kubernetes 실행 시)

### Clone Repository

```bash
git clone https://github.com/handgonpo/subject13_ai_platform.git
cd subject13_ai_platform
```

### Environment Configuration

```bash
cp .env.example .env
```

`.env` 파일에 DB 비밀번호, Django Secret Key 및
AI 서버 설정을 작성합니다.

### Docker Deployment

```bash
docker compose build
docker compose up -d postgres redis
```

최초 실행 시 PostgreSQL 업무용 계정 및 DB를 생성하고
마이그레이션을 실행합니다.

```bash
docker compose exec postgres createuser -U postgres -P --createdb kimchi_app
docker compose exec postgres createdb -U postgres -O kimchi_app kimchi_vision
docker compose run --rm django python manage.py migrate
docker compose up -d
docker compose ps
```

### Kubernetes Deployment

최초 이미지 빌드 및 모델 준비, YAML 적용은
[Kubernetes Deployment Guide](deploy/k8s/README.md)를 참고합니다.

```bash
./deploy/start_k8s.sh
```

### Service Endpoints

| Service | URL |
|---|---|
| Django Web | http://localhost:8000 |
| FastAPI Swagger | http://localhost:8001/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

> 위 주소는 Docker Compose 실행 기준입니다.
> Kubernetes 및 외부 AI 서버 사용 시 설정에 따라 달라집니다.
> AI 모델 가중치와 실제 환경변수는 GitHub에 포함하지 않습니다.

---

## 14. Technical Documentation

| Document | Description |
|---|---|
| [기능정의서](docs/01_기능정의서.md) | 서비스 요구사항 및 기능 정의 |
| [DB 설계서](docs/02_DB설계서/) | ERD, Lakehouse, Data Mart |
| [API 명세서](docs/03_API명세서/) | REST API 및 데이터 인터페이스 |
| [화면설계서](docs/04_화면설계서/) | UI 및 서비스 화면 설계 |
| [실행검증 및 연결도](docs/05_실행검증및연결도/) | 기능 및 통합 테스트 |
| [AI Model](AI/detection-model/) | 모델 학습 및 성능 평가 |
| [Monitoring](monitoring/) | 메트릭 및 대시보드 설정 |
| [Deployment](deploy/) | Kubernetes 및 AWS 배포 |

---

## 15. Project Roadmap

- 산업용 카메라 연속 촬영 및 검사 자동화 안정화
- Edge AI 장비 기반 장시간 운영 검증
- 실시간 검사 이벤트의 Lakehouse 자동 적재 검증
- Data Mart 증분 갱신 및 KPI 대시보드 고도화
- 모델 버전 관리 및 데이터 드리프트 분석
- 작업자 안전 이벤트와 실제 설비 제어 연동 검증

---

<div align="center">

### From Industrial Data to Edge Intelligence

**Data Collection → Vision AI → Edge Serving → Data Engineering → Monitoring**

비솔 현장 데이터 기반 Vision AI & Vertical AI 융합 전문가 양성

KH정보교육원 · Project Portfolio

</div>
