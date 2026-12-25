permit (
  principal,
  action == AgentCore::Action::"FULL_TOOL_NAME",
  resource == AgentCore::Gateway::"GATEWAY_ARN"
) when {
  context.input.dollars > 0 && context.input.dollars <= 500
};
