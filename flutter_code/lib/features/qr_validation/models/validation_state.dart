import 'package:flutter/material.dart';

enum ValidationOutcome { idle, granted, invalid, redeemed, error }

class ValidationState {
  const ValidationState({
    required this.outcome,
    this.message,
    this.scannedCode,
    this.isLoading = false,
  });

  final ValidationOutcome outcome;
  final String? message;
  final String? scannedCode;
  final bool isLoading;

  Color get color {
    return switch (outcome) {
      ValidationOutcome.granted => Colors.green,
      ValidationOutcome.invalid => Colors.red,
      ValidationOutcome.redeemed => Colors.orange,
      ValidationOutcome.error => Colors.red,
      ValidationOutcome.idle => Colors.grey,
    };
  }

  String get title {
    return switch (outcome) {
      ValidationOutcome.idle => 'Ready to scan',
      ValidationOutcome.granted => 'QR Validated',
      ValidationOutcome.invalid => 'Invalid QR Code',
      ValidationOutcome.redeemed => 'Already Redeemed',
      ValidationOutcome.error => 'Error',
    };
  }
}

