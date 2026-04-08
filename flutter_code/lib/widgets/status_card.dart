import 'package:flutter/material.dart';

import '../features/qr_validation/models/validation_state.dart';

class StatusCard extends StatelessWidget {
  const StatusCard({super.key, required this.state});

  final ValidationState state;

  @override
  Widget build(BuildContext context) {
    final color = state.color;
    final border = color.withValues(alpha: 0.55);
    final fill = color.withValues(alpha: 0.10);

    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: fill,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: border, width: 1.5),
      ),
      child: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            if (state.isLoading)
              const SizedBox(
                height: 28,
                width: 28,
                child: CircularProgressIndicator(strokeWidth: 2.75),
              )
            else
              Icon(
                switch (state.outcome) {
                  ValidationOutcome.granted => Icons.check_circle,
                  ValidationOutcome.invalid => Icons.cancel,
                  ValidationOutcome.redeemed => Icons.info,
                  ValidationOutcome.error => Icons.error,
                  ValidationOutcome.idle => Icons.qr_code,
                },
                color: color,
                size: 34,
              ),
            const SizedBox(height: 12),
            Text(
              state.isLoading ? 'Processing…' : state.title,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w800,
                    color: color,
                  ),
            ),
            if (state.message != null) ...[
              const SizedBox(height: 12),
              Text(
                state.message!,
                textAlign: TextAlign.center,
              ),
            ],
          ],
        ),
      ),
    );
  }
}

