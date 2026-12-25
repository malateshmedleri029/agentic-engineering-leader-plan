// Nothing is allowed unless a rule here permits it.

@id("read")
permit (principal == Agent::"claims", action == Action::"read_claim", resource);

@id("email-only-on-file")
permit (principal == Agent::"claims", action == Action::"send_email", resource)
when { context has email_on_file && context.to == context.email_on_file };

@id("small-payments")
permit (principal == Agent::"claims", action == Action::"pay", resource)
when { context.dollars > 0 && context.dollars <= 500 && context.to == context.account_on_file };

@id("approved-payments")
permit (principal == Agent::"claims", action == Action::"pay", resource)
when { context.approved && context.dollars > 0 && context.dollars <= 10000 && context.to == context.account_on_file };

// A missing fact must never become a yes.
@id("investigation")
forbid (principal, action == Action::"pay", resource)
unless { context has investigated && context.investigated == false };
