# Paulo César Moraes

**Machine Learning Engineer** in Brazil (UTC-3), open to remote roles.<br>
[LinkedIn](https://linkedin.com/in/pcmoraesmenezes) · [Email](mailto:cesarmoraesdemenezespaulo@gmail.com)

I take machine learning models from notebook to production and keep them reliable once they are live. I work mostly with computer vision, MLOps and LLM agents.

What interests me is what happens after training: retraining without breaking what works, testing a new model on live traffic before it replaces the old one, and making it fit the hardware that is really available.

### Selected work

**[A vision model on a server without a GPU](https://github.com/pcmoraesmenezes/puma-dinov2-segmenter)**<br>
DINOv2 finds cells in cancer slides, but took over five seconds per image on CPU. I tested seven ways of making it lighter, measured what each one costs in accuracy, and put the winner behind an API that answers in 0.62 s. [Watch it run](https://youtu.be/1rvBnQTgiLE).

**[Is a lakehouse worth it?](https://github.com/pcmoraesmenezes/inmet-lakehouse)**<br>
Ten years of weather data from all of Brazil, loaded into PostgreSQL and into Databricks to compare what each one costs to run and to change. PostgreSQL wins the small lookups. On the heaviest query, one minute became two seconds.

**[An agent that watches prices](https://github.com/pcmoraesmenezes/ThanatosAgent)**<br>
You ask on Telegram. It searches the stores, remembers what it saw and writes back when the price reaches your target. Built with LangGraph, with full-text and vector search in a single PostgreSQL query.

**[Next week's power demand in Brazil](https://github.com/pcmoraesmenezes/energy-demand-forecast-pipeline)**<br>
A forecast is only useful if it beats repeating last week. This one does, by a fifth. Airflow brings in the new data every week and MLflow keeps the record of every training run.

### Stack

**Machine learning:** PyTorch, TensorFlow, scikit-learn, XGBoost, Hugging Face, YOLO, DINOv2, ONNX

**LLMs and agents:** LangGraph, LangChain, RAG, pgvector, Gemini, Claude

**MLOps and cloud:** AWS, SageMaker, Google Cloud, Azure, Docker, Terraform, Airflow, MLflow, CI/CD, Prometheus, Grafana

**Data:** PostgreSQL, SQL Server, BigQuery, Databricks, Spark, Delta Lake, Snowflake, Metabase, Streamlit

**Languages and APIs:** Python, SQL, TypeScript, C# and .NET, FastAPI, React
