from langfuse import get_client

lf = get_client()

with lf.start_as_current_span(
    name="pipeline",
    metadata={"pipeline_id": "123", "experiment": "A1"}
) as trace:   # this is the trace or the root span

    # span
    with lf.start_as_current_span(
        name="db_query",
        metadata={"sql": "SELECT * FROM users"}
    ) as span:
        # You can update metadata later
        span.update(metadata={"rows_returned": 42})
        span.update(metadata={"rows_returned": 43})  # this will be saved , not the above as its changes before the cntx manger/the span is closed 
        
        # Adding a score to this span
        span.score(
            name="db_latency_ok",
            value=True,
            data_type="BOOLEAN",
            comment="Returned fast"
        )

    # LLM Generation (specialized span)
    with lf.start_as_current_generation(
        name="chat_step",
        model="gpt-4o",
        input="give me some ans",
        usage_details={"prompt_tokens": 15},  # tokens using initially may be 
        metadata={"agent": "faq-bot", "custome.my.value": 12354}  # this is my custm field 
    ) as gen:
        gen.update(
            output="To give ans i need som context",
            usage_details={"completion_tokens": 60},  # more tokens added 
            cost_details={"input": 0.0015, "output": 0.0030}  # manualy giveing  cost
        )
        # Add evaluation score
        gen.score(
            name="helpfulness",
            value=0.8,
            data_type="NUMERIC",
            comment="Good but not perfect"
        )

lf.flush()

# # breakpoint()
# from opentelemetry import trace
# from opentelemetry.sdk.trace import TracerProvider
# from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

## Add a console exporter (human-readable JSON)
# trace.get_tracer_provider().add_span_processor(
#     SimpleSpanProcessor(ConsoleSpanExporter())
# )
# with langfuse.start_as_current_span(name="top-level-task") as span1:
#     langfuse.update_current_trace(user_id="alice")
#     breakpoint()

#     span1.score(
#         name="factuality",
#         value=0.85,
#         data_type="NUMERIC",
#         config_id="my_test_config",
#         comment="Response mostly accurate"
#     )

#     # Or score the entire trace:
#     langfuse.score_current_trace(
#         name="overall_quality",
#         value="good",
#         data_type="CATEGORICAL",
#         comment="Overall, the response is good"
#     )
#     with langfuse.start_as_current_span(name="sub-step-1") as span2:
#         span2.update(input={"x": 5})
#         span2.update(output={"y": 25})
#     # breakpoint()
#     with langfuse.start_as_current_span(name="sub-step-2") as span3:
#         span3.update(input={"msg": "hello"})
#         span3.update(output={"msg": "world"})

# langfuse.flush()

# # breakpoint()


# # with langfuse.start_as_current_span(name="new_user-request", input={"query": "Tell me a joke"}) as root_span:
# #     with langfuse.start_as_current_generation(
# #         name="llm-call",
# #         model="gpt-4",
# #         input={"messages": [{"role": "user", "content": "Tell me a joke"}]},
# #         model_parameters={"temperature": 0.5}
# #     ) as gen:
# #         response = "Here's a joke..."
# #         token_usage = {"prompt_tokens": 5, "completion_tokens": 10}
# #         gen.update(output=response, usage_details=token_usage)

# #         gen.score(name="accuracy", value=0.92, data_type="NUMERIC")
# #         root_span.score(name="acccy", value=0.1, data_type="NUMERIC")

# #         with langfuse.start_as_current_span(name="sub-step-1") as span2:
# #             span2.update(input={"x": 5})
# #             span2.update(output={"y": 25})

# #     with langfuse.start_as_current_span(name="sub-step-1") as span2:
# #         span2.update(input={"x": 5})
# #         span2.update(output={"y": 25})
    
# #     root_span.update(output={"joke": response})

# # breakpoint()
# # @observe(name="handle-user-query")
# # def handle_user_query(user_input, user_id):
# #     langfuse.update_current_trace(user_id=user_id, tags=["chat"])
# #     return generate_response(user_input)
# # handle_user_query("helllo-custome","121")
# # @observe(name="generate_res", as_type="generation")
# # def generate_response(prompt):
# #     # Simulated LLM call
# #     return {"answer": f"Echo: {prompt}"}

# # generate_response()
# # breakpoint()

# langfuse.flush()




# Can add metadata to the span ,an may consider that as a metric (kind of score) but the backedn dont know what is ts we need to change backend code to accesptthe same 