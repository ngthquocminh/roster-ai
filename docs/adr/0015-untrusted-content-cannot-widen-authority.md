# Untrusted content cannot widen authority (AD-15)

Prompts, messages, fixture fields, model output and tool output are untrusted data, and tool checks use only server-side state. Arbitrary SQL, shell, open network access and runtime tool installation do not exist. Provider hidden reasoning is discarded, and telemetry excludes prompt, workforce and schedule content by default. A model outage disables only the agent: Scenario Data, saved results and the manual solver path keep working under the same controls.
