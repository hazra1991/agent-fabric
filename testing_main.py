from langfuse import get_client

lf = get_client()


from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

# Add a console exporter (human-readable JSON)
trace.get_tracer_provider().add_span_processor(
    SimpleSpanProcessor(ConsoleSpanExporter())
)
breakpoint()
# Root trace (a trace == tree of spans)
with lf.start_as_current_span(
    name="root_pipeline",
    input={"intent": "user_asks_question"}
) as root_span:
    # Attach trace-level metadata and tags
    root_span.update_trace(
        user_id="user_123",
        session_id="sess_abc",
        tags=["demo", "pipeline", "v3"]
    )
    root_span.update(metadata={"pipeline_version": "0.1", "team": "aget-team"})
    # -------- A normal Span Example --------
    print("This is A normal span=============================================\n")

    with lf.start_as_current_span(
        name="db_query",
        input={"sql": "SELECT * FROM users WHERE active=1"}
    ):
        # simulate work
        lf.update_current_span(output={"rows": 42})
        lf.update_current_span(metadata={"db": "users"})
        # add structured score  : score are Metrics but not metric data models they are just sent in attributes and backed parses
        lf.score_current_span(
            name="db_latency_ok",
            value=True,
            data_type="BOOLEAN",
            comment="Query returned within SLA"
        )
        # add event (log-like)  butbhese are not Oztel logs data Models
        lf.update_current_span(
            level="INFO",
            status_message="Fetched 42 active users",
            metadata={"my_new_metric":"Somevalue"}
        )
    breakpoint()
    print("This is Generation Example=============================================\n")
    # -------- Generation Example (Span modified for llm generatons langfuse specific)  --------
    with lf.start_as_current_generation(
        name="llm_answer",
        model="gpt-4",
        input="What is earth?",
        usage_details={"prompt_tokens": 12}
    ) as gen:
        # simulate model output
        answer = "earth is a planet."

        gen.update(
            output=answer,
            usage_details={"completion_tokens": 28},
            metadata={"agent": "fake-custome-agent", "custome.my.value": 12345}  # My fake metric simulation
        )
        # add manual cost (optional)
        gen.update(cost_details={"input_cost": 0.00024, "output_cost": 0.00056})

        # add evaluation scores
        gen.score(name="accuracy", value=0.9, data_type="NUMERIC")
        gen.score(name="helpfulness", value="high", data_type="CATEGORICAL")

    # -------- Event at root trace --------
    root_span.update(level="INFO", statusMessage="Pipeline finished successfully")
    print("This is root-span completed=============================================\n")


lf.flush()

