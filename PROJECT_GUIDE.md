# دليل شامل لمشروع Mini-RAG 📘

هذا الملف يشرح فكرة المشروع من الصفر، وهيكلة كل فولدر وملف فيه، وكيفية عمل كل جزء، بالإضافة إلى توضيح النقطة التي توقف عندها الكورس والأجزاء التي لا تزال غير مكتملة.

---

## 1. يعني إيه Mini-RAG؟ (الفكرة الأساسية)

**RAG** هي اختصار لـ **Retrieval-Augmented Generation** (التوليد المعزز بالاسترجاع).

### المشكلة التي يحلها الـ RAG:
نماذج اللغة الكبيرة (**LLMs**) مثل GPT أو Gemini لا تعرف شيئاً عن ملفاتك الخاصة (ملفات PDF أو مستندات شركتك أو مذكراتك)، ومعلوماتها محدودة بما تدربت عليه فقط.

### الحل:
بدلاً من أن يسأل المستخدم الـ LLM مباشرة، يقوم النظام بـ 4 خطوات رئيسية:

1. **رفع الملفات (Upload):** ترفع ملفاتك (`.pdf` أو `.txt`) على السيرفر وتُحفظ بياناتها في قاعدة البيانات.
2. **التجهيز والتقطيع (Processing & Chunking):** يقرأ النظام محتوى الملف ويقطعه إلى أجزاء صغيرة متداخلة اسمها **Chunks** (مثلاً كل 100 حرف مع تداخل 20 حرفاً لعدم ضياع المعنى).
3. **التحويل لأرقام والفهرسة (Embedding & Indexing):**
   - يتم تحويل كل Chunk إلى **Vector** (مصفوفة أرقام تعبّر عن المعنى الدلالي للنص) باستخدام نموذج Embedding (مثل `all-MiniLM-L6-v2` من HuggingFace أو OpenAI أو Gemini).
   - تُخزن هذه الـ Vectors في **Vector Database** (مثل Qdrant أو PostgreSQL pgvector).
4. **الاسترجاع والإجابة (Retrieval & Generation):**
   - عندما يسأل المستخدم سؤالاً، يتحول السؤال أيضاً إلى **Vector**.
   - نبحث في الـ Vector DB عن أقرب `limit` (مثلاً 5) Chunks تشابه سؤال المستخدم.
   - نجمع هذه الـ Chunks ونضعها داخل **Prompt** منسّق (Template) ثم نرسله للـ LLM ليُجيب بناءً على هذه المستندات فقط.

```mermaid
flowchart LR
    A["1. رفع ملف (PDF / TXT)"] --> B["2. تقطيع النص (Chunks)"]
    B --> C["حفظ النصوص في PostgreSQL"]
    B --> D["3. تحويل لـ Vectors (Embedding)"]
    D --> E["تخزين في Vector DB (Qdrant / pgvector)"]
    F["سؤال المستخدم"] --> G["تحويل السؤال لـ Vector"]
    G --> H["4. بحث عن أقرب Chunks"]
    E --> H
    H --> I["تجميع Prompt + السياق"]
    I --> J["إرسال لـ LLM (Gemini / OpenAI / Cohere / HF)"]
    J --> K["الإجابة النهائية"]
```

---

## 2. تطور المشروع أثناء الكورس (لماذا يوجد MongoDB و PostgreSQL و Qdrant؟)

إذا لاحظت وجود أشياء تبدو متداخلة، فهذا طبيعي لأن الكورس يتدرج في التقنيات:
- **المرحلة الأولى من الكورس:** كان المشروع يستخدم **MongoDB** لحفظ بيانات المشاريع والملفات والـ Chunks (لذلك تجد `motor` و `pydantic-mongo` في `requirements.txt`، وبقايا كود معلّقة في `ProjectModel.py`، وخدمة `mongodb` في `docker-compose.yml`).
- **المرحلة الثانية (الحالية):** تم التحول إلى **PostgreSQL** باستخدام **SQLAlchemy (Async)** و **Alembic** للـ Migrations، وإضافة **pgvector** بجانب **Qdrant** كخيار لتخزين الـ Vectors.
- المشروع حالياً في منتصف الانتقال من **Qdrant** إلى **pgvector**.

---

## 3. التقنيات المستخدمة (Tech Stack)

| التقنية | الدور في المشروع |
| :--- | :--- |
| **FastAPI + Uvicorn** | بناء الـ API السريع وتشغيل السيرفر مع توثيق تلقائي (`/docs`). |
| **Pydantic Settings** | قراءة إعدادات `.env` والتحقق من أنواعها. |
| **PostgreSQL + SQLAlchemy + asyncpg** | قاعدة البيانات العلائقية الأساسية (Async) لحفظ المشاريع والملفات والـ Chunks. |
| **Alembic** | إدارة تغييرات جداول قاعدة البيانات (Database Migrations). |
| **Qdrant / pgvector** | قواعد بيانات المتجهات (Vector DB) للبحث الدلالي. |
| **LangChain (`PyMuPDFLoader`, `TextLoader`, `RecursiveCharacterTextSplitter`)** | قراءة ملفات PDF و TXT وتقطيعها إلى Chunks. |
| **LLM Providers** | دعم مرن لأكثر من مزود: OpenAI (أو Ollama المتوافق معه)، Gemini، Cohere، HuggingFace. |
| **Docker Compose** | تشغيل قواعد البيانات (`mongodb` و `pgvector`) بسهولة في حاويات. |

---

## 4. شرح كل فولدر وكل ملف في المشروع

### أ. الجذر وملفات Docker (`/` و `docker/`)
- `README.md`: ملف التوثيق الأولي للمشروع (يعكس النسخة القديمة المعتمدة على MongoDB و Qdrant).
- `docker/docker-compose.yml`: يشغّل حاويتين:
  - `mongodb` على بورت `27017`
  - `pgvector` (PostgreSQL 18 مع إضافة pgvector) على بورت `5433` (مربوط ببورت `5432` داخل الحاوية).
- `docker/.env` و `docker/.env.example`: متغيرات البيئة الخاصة بتشغيل Docker.

---

### ب. نقطة البداية والإعدادات (`src/`)
- `src/main.py`: نقطة انطلاق تطبيق FastAPI:
  - عند التشغيل (`@app.on_event("startup")`):
    1. ينشئ اتصال Async بـ PostgreSQL (`app.db_engine` و `app.db_client`).
    2. يستخدم `LLM_Provider_Factory` لإنشاء عميل التوليد (`app.generation_client`) وعميل الـ Embedding (`app.embedding_client`).
    3. يستخدم `VectorDbProviderFactory` للاتصال بـ Vector DB (`app.vector_database_client`).
    4. يجهز `app.templete_parser` لاختيار لغة الـ Prompts (`en` أو `ar`).
  - عند الإغلاق (`@app.on_event("shutdown")`): يغلق الاتصال بـ PostgreSQL والـ Vector DB.
  - يربط الـ Routers الثلاثة: `base`, `data`, `nlp`.
- `src/helpers/config.py`: يحتوي على كلاس `Settings` الذي يقرأ كل الإعدادات من `src/.env` (مثل مفاتيح API، إعدادات Postgres، حجم الملف الأقصى، لغة الـ Prompt، وإعدادات Vector DB).
- `src/.env.example`: نموذج لملف `.env` يوضح القيم المطلوبة.
- `src/requirements.txt`: قائمة المكتبات المطلوبة لتشغيل المشروع.

---

### ج. نقاط النهاية — الـ API (`src/routes/`)
تحتوي على تعريف الـ Endpoints، وتستقبل الطلبات وتمررها للـ Controllers و Models:

1. **`src/routes/base.py`** (`prefix="/api/v1"`):
   - `GET /api/v1/`: مسار ترحيبي يرجع اسم التطبيق وإصداره (`APP_NAME`, `APP_VERSION`).

2. **`src/routes/data.py`** (`prefix="/api/v1/data"`):
   - `POST /api/v1/data/upload/{project_id}`:
     - يتحقق من صحة الملف (النوع والحجم) عبر `DataController`.
     - ينشئ اسم ملف فريد ويحفظ الملف على القرص في `src/assets/files/{project_id}/`.
     - يسجل بيانات الملف في جدول `assets` في PostgreSQL ويرجع `file_id`.
   - `POST /api/v1/data/process/{project_id}`:
     - يستقبل `ProcessDataRequest` (`file_id`, `chunk_size`, `overlap_size`, `do_reset`).
     - يجلب الملف المحدد (أو كل ملفات المشروع لو لم يُرسل `file_id`).
     - يستخدم `ProcessController` لقراءة الملف وتقطيعه إلى Chunks، ثم يحفظها في جدول `chunks` في PostgreSQL.

3. **`src/routes/nlp.py`** (`prefix="/api/v1/nlp"`):
   - `POST /api/v1/nlp/index/push/{project_id}`:
     - يقرأ الـ Chunks الخاصة بالمشروع من PostgreSQL صفحة بصفحة (Pagination)، ويحولها لـ Vectors ويرفعها إلى الـ Vector DB (`project_{id}_collection`).
   - `GET /api/v1/nlp/index/info/{project_id}`:
     - يرجع معلومات الـ Collection الخاصة بالمشروع من الـ Vector DB (عدد النقاط، الإعدادات...).
   - `POST /api/v1/nlp/index/search/{project_id}`:
     - يستقبل نص السؤال (`text`) وعدد النتائج (`limit`)، ويبحث دلالياً في الـ Vector DB ويرجع أقرب الـ Chunks مع درجة التشابه (`score`).
   - `POST /api/v1/nlp/index/answer/{project_id}`:
     - ينفذ دورة **RAG كاملة**: يبحث عن أقرب Chunks، يبني الـ Prompt، ويرسله للـ LLM ليرجع الإجابة (`answer`) مع `full_prompt` و `chat_history`.

4. **`src/routes/schemes/`**:
   - `data.py`: نموذج Pydantic `ProcessDataRequest` للتحقق من مدخلات `/process`.
   - `nlp.py`: نماذج Pydantic `push_index_request` و `search_index_request`.

---

### د. منطق العمل — الـ Controllers (`src/controllers/`)
- `BaseController.py`: الكلاس الأب لكل الـ Controllers؛ يحدد مسارات `assets/files/` و `assets/databases` ويوفر دوال مساعدة مثل `generate_random_string`.
- `project_controller.py`: (`projectController`) ينشئ ويرجع مسار المجلد الخاص بكل مشروع داخل `assets/files/{project_id}`.
- `DataController.py`: يتأكد من نوع الملف (`text/plain` أو `application/pdf`) وحجمه (`FILE_MAX_SIZE`)، وينظف اسم الملف ويضيف له نصاً عشوائياً لمنع التكرار.
- `ProcessController.py`:
  - يختار Loader المناسب (`TextLoader` أو `PyMuPDFLoader`) حسب الامتداد.
  - يستخدم `RecursiveCharacterTextSplitter` لتقطيع النصوص إلى `chunk_size` مع `overlap_size` مع الحفاظ على الـ `metadata`.
- `NLPController.py`: العقل المدبر للـ RAG:
  - `create_collection_name`: يسمي الـ Collection باسم `project_{project_id}_collection`.
  - `index_into_vector_db`: يحول النصوص إلى Vectors عبر `embedding_client` ويرفعها للـ Vector DB.
  - `search_vector_db`: يحول سؤال المستخدم إلى Vector ويبحث في الـ Vector DB.
  - `answer_rag_question`: يسترجع المستندات، يركب `system_prompt` و `document_prompt` و `footer_prompt` من `templete_parser`، ويرسلها لـ `generation_client` لإنتاج الإجابة.

---

### هـ. نماذج البيانات وقواعد البيانات (`src/models/`)

#### 1. طبقة التعامل مع SQLAlchemy (`src/models/`)
- `BaseDataModel.py`: الكلاس الأساسي الذي يستقبل `db_client` وإعدادات التطبيق.
- `ProjectModel.py`: عمليات CRUD على المشاريع (`create_project`, `get_project_or_create_by_id`, `get_all_projects` مع pagination).
- `assetmodel.py`: (`AssetModel`) تسجيل وجلب الملفات المرفوعة المرتبطة بكل مشروع.
- `chunkmodel.py`: (`ChunkModel`) إدخال الـ Chunks على دفعات (`insert_many_chunks`)، جلبها بالصفحات (`get_project_chunks`)، وحذفها (`delete_chunks_by_project_id`).

#### 2. تصميم الجداول والـ Migrations (`src/models/db_schemes/mini_rag_DB/`)
- `schemes/mini_rag_DB_base.py`: تعريف `SQLAlchemyBase`.
- `schemes/project.py`: جدول `projects` (`project_id`, `project_uuid`, `created_at`, `updated_at`).
- `schemes/asset.py`: جدول `assets` (`asset_id`, `asset_uuid`, `asset_type`, `asset_name`, `asset_size`, `asset_config`, `asset_project_id`).
- `schemes/data_chunk.py`:
  - جدول `chunks` (`chunk_id`, `chunk_uuid`, `chunk_text`, `chunk_metadata`, `chunk_order`, `chunk_project_id`, `chunk_asset_id`).
  - كلاس Pydantic `RetriveeDocument` (`text`, `score`) لتمثيل نتائج البحث من Vector DB.
- `alembic/`: ملفات الهجرة (Migrations) لإنشاء وتعديل الجداول في PostgreSQL (مثل تعديل عمود `chunk_text` من `String(50)` إلى `Text`).

#### 3. الثوابت (`src/models/enums/`)
- `AssetTypeEnum.py`: أنواع الأصول (`FILE = "file"`).
- `databasenum.py`: أسماء المجموعات/الجداول (`projects`, `chunks`, `assets`).
- `processing_enum.py`: الامتدادات المدعومة للمعالجة (`.txt`, `.pdf`).
- `response_enum.py`: رسائل الحالة الموحدة التي يرجعها الـ API (مثل `FILE_UPLOADED_SUCCESS`, `RAG_ANSWER_GENERATION_SUCCESS`, إلخ).

---

### و. مخازن الذكاء الاصطناعي والـ Vector DB (`src/stores/`)

#### 1. مزودو نماذج اللغة (`src/stores/llm/`)
مصممة بنمط **Factory + Interface** لتسهيل التبديل بين أي مزود بمجرد تغيير `.env`:
- `LLM_interface.py`: الواجهة المجردة (`LLMInterface`) التي تلزم كل مزود بوجود: `set_generation_model`, `set_embedding_model`, `generate_text`, `embed_text`, `construct_prompt`.
- `LLMenum.py`: أسماء المزودين (`OPENAI`, `COHERE`, `GEMINI`, `HUGGINGFACE`) وأدوار المحادثة (`system`, `user`, `assistant` / `model`).
- `LLM_Provider_Factory.py`: ينشئ المزود المطلوب حسب الإعدادات.
- `providers/`:
  - `OpenAiProvider.py`: يدعم OpenAI وأيضاً **Ollama** المحلي عبر `OPENAI_API_URL`.
  - `GeminiProvider.py`: يتصل بـ Google Gemini REST API للتوليد والـ Embedding.
  - `CoHereProvider.py`: يستخدم مكتبة `cohere` الرسمية.
  - `HuggingFaceProvider.py`: يشغّل نماذج محلية عبر `SentenceTransformer` للـ Embeddings و `transformers.pipeline` للتوليد.
- `templetes/`:
  - `templete_parser.py`: يقرأ قوالب الـ Prompts حسب اللغة المختارة (`PRIMARY_LANGUAGE`) مع لغة احتياطية (`DEFAULT_LANG`).
  - `locales/en/rag.py` و `locales/ar/rag.py`: تحتوي على `system_prompt`, `document_prompt`, `footer_prompt` بالإنجليزية والعربية.

#### 2. مزودو قواعد المتجهات (`src/stores/vectordb/`)
- `VectorDbInterface.py`: الواجهة المجردة لعمليات Vector DB (`connect`, `create_collection`, `insert_many`, `search_by_vector`, إلخ).
- `VectorDbEnums.py`: أسماء المزودين (`QDRANT`, `PGVECTOR`)، طرق حساب المسافة (`COSINE`, `EUCLIDEAN`, `DOT_PRODUCT`)، وإعدادات جداول pgvector.
- `VectorDbProviderfactory.py`: ينشئ مزود الـ Vector DB.
- `providers/QdrantDBProvider.py`: تطبيق كامل وجاهز للعمل مع Qdrant المحلي (`src/qdrant_db/`).
- `providers/PGVectorProvider.py`: تطبيق مبدئي للتعامل مع `pgvector` داخل PostgreSQL (لا يزال قيد التطوير — راجع القسم 6).

---

### ز. الملفات وقواعد البيانات المحلية (`src/assets/` و `src/qdrant_db/`)
- `src/assets/files/{project_id}/`: تخزن فيه الملفات الفعلية التي تم رفعها (حالياً توجد ملفات للمشاريع `1`, `2`, `3`).
- `src/qdrant_db/`: قاعدة بيانات Qdrant المحلية على القرص (تحتوي بالفعل على Collections للمشاريع `1`, `2`, `3`).

---

## 5. إزاي تشغل المشروع الآن؟ (Quick Start)

1. **تأكد من إعداد ملف البيئة:**
   تأكد من وجود `src/.env` (منسوخ ومعدّل من `src/.env.example`) وبه مفاتيح الـ API وإعدادات PostgreSQL المطابقة لـ `docker-compose.yml` (بورت `5433` لـ pgvector إذا استخدمت Docker).
2. **شغّل قاعدة البيانات عبر Docker:**
   ```bash
   cd docker
   docker-compose up -d
   ```
3. **نفّذ الـ Migrations لـ PostgreSQL (إذا كانت قاعدة البيانات جديدة):**
   ```bash
   cd src/models/db_schemes/mini_rag_DB
   alembic upgrade head
   ```
4. **شغّل سيرفر FastAPI (من داخل مجلد `src` باستخدام بيئة Conda الخاصة بالمشروع):**
   ```bash
   cd src
   uvicorn main:app --reload
   ```
5. **جرّب الـ API:**
   افتح المتصفح على: `http://localhost:8000/docs` لتجربة الـ Endpoints بالترتيب:
   `upload` ⬅️ `process` ⬅️ `index/push` ⬅️ `index/search` أو `index/answer`.

---

## 6. فين وقفت في الكورس؟ (أجزاء غير مكتملة وملاحظات مهمة)

عند مراجعة الكود، هذه هي النقاط التي توقف عندها المشروع وتحتاج انتباهاً عند استكمال الكورس:

1. **`PGVectorProvider.py` غير مكتمل وفيه أخطاء برمجية:**
   - في `connect()`: يوجد خطأ مطبعي في جملة SQL (`"}ٌُCREATE SESSION IF NOT EXISTS VECTOR"` بدلاً من `CREATE EXTENSION IF NOT EXISTS vector`).
   - استخدام `async with self.db_client as session:` بدلاً من `self.db_client()` (لأن `app.db_client` هي `sessionmaker`).
   - في `create_collection()`: صياغة الـ SQL فيها فواصل زائدة ونقص في الـ f-string.
   - في `search_by_vector()`: ينقص قوس فتح بعد `1-` في `1-{PgvectorTableSchemaEnum.VECTOR.value}<=> :vector)` وفواصل بين أسطر SQL.
2. **`VectorDbProviderfactory.py` لا يدعم `PGVECTOR` بعد:**
   - الدالة `create_provider` تتحقق فقط من `VectorDbEnum.QDRANT.value` وترجع `None` لأي قيمة أخرى. (استخدام `VECTORDATABASEBACKEND="QDRANT"` هو ما يعمل حالياً).
3. **التوافق بين Sync و Async في `NLPController.py`:**
   - `QdrantDBProvider` يعمل بشكل متزامن (Sync)، بينما `PGVectorProvider` مكتوب كـ `async`. حالياً `NLPController.py` يستدعي دوال `vector_db_client` بدون `await`، لذا سيعمل مع Qdrant فقط حتى يتم توحيدهما.
4. **تمرير نص السؤال إلى `footer_prompt` في `NLPController.py`:**
   - في `answer_rag_question()`: يتم استدعاء `self.templete_parser.get("rag", "footer_prompt")` بدون تمرير `query`، وملفات `locales/en/rag.py` و `locales/ar/rag.py` لا تحتوي على متغير `$query` بعد `footer_prompt`. بالتالي الـ LLM قد لا يرى نص السؤال نفسه داخل الـ prompt النهائي إلا إذا أُضيف `$query` وتم تمريره.
5. **ملاحظة في `src/routes/data.py` (السطر 142-143):**
   - تنفيذ `delete_chunks_by_project_id` عند `do_reset == 1` موجود **داخل** حلقة `for` التي تمر على ملفات المشروع؛ يعني لو هناك أكثر من ملف، معالجة الملف الثاني ستمسح Chunks الملف الأول. الأفضل نقل `do_reset` قبل الـ `for` loop.
6. **قيمة `EMBEDDING_MODEL_SIZE` في `src/.env.example`:**
   - مكتوبة `348` لنموذج `all-MiniLM-L6-v2`، بينما الحجم الفعلي لهذا النموذج هو `384` (كما هو مكتوب في تعليق داخل `NLPController.py`). تأكد من تعديلها في `.env` إلى `384` لو استخدمت هذا النموذج.
