forbid (
  principal,
  action == AgentCore::Action::"FULL_TOOL_NAME",
  resource == AgentCore::Gateway::"GATEWAY_ARN"
) when {
  ["C-9"].contains(context.input.claim)
};
