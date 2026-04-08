import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:flutter/material.dart';

import '../../features/qr_validation/models/validation_state.dart';
import '../../features/qr_validation/services/qr_validation_service.dart';
import '../../widgets/status_card.dart';
import '../scan/scan_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final QrValidationService _service = QrValidationService();

  ValidationState _state = const ValidationState(outcome: ValidationOutcome.idle);

  Future<void> _scanAndValidate() async {
    final scanned = await Navigator.of(context).push<String>(
      MaterialPageRoute(builder: (_) => const ScanScreen()),
    );
    if (!mounted) return;
    if (scanned == null || scanned.trim().isEmpty) return;
    await _validateCode(scanned.trim());
  }

  Future<void> _validateCode(String code) async {
    setState(() {
      _state = ValidationState(
        outcome: ValidationOutcome.idle,
        scannedCode: code,
        isLoading: true,
      );
    });

    try {
      final outcome = await _service.validateAndRedeem(code);

      setState(() {
        _state = ValidationState(
          outcome: outcome,
          scannedCode: code,
          message: switch (outcome) {
            ValidationOutcome.granted => 'QR Code redeemed successfully.',
            ValidationOutcome.invalid => 'Please try with different QR code.',
            ValidationOutcome.redeemed => 'This QR code was already redeemed.',
            ValidationOutcome.error => 'Something went wrong.',
            ValidationOutcome.idle => null,
          },
        );
      });
    } on FirebaseException catch (e) {
      setState(() {
        _state = ValidationState(
          outcome: ValidationOutcome.error,
          scannedCode: code,
          message: e.message ?? e.code,
        );
      });
    } catch (e) {
      setState(() {
        _state = ValidationState(
          outcome: ValidationOutcome.error,
          scannedCode: code,
          message: e.toString(),
        );
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        backgroundColor: Theme.of(context).colorScheme.inversePrimary,
        title: const Text('QR Redeemer'),
      ),
      body: SafeArea(
        child: Column(
          children: [
            Expanded(
              child: Center(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: ConstrainedBox(
                    constraints: const BoxConstraints(maxWidth: 320),
                    child: AspectRatio(
                      aspectRatio: 1,
                      child: StatusCard(state: _state),
                    ),
                  ),
                ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  FilledButton.icon(
                    onPressed: _state.isLoading ? null : _scanAndValidate,
                    icon: const Icon(Icons.qr_code_scanner),
                    label: const Text('Scan QR Code'),
                  ),
                  const SizedBox(height: 12),
                  OutlinedButton(
                    onPressed: _state.isLoading
                        ? null
                        : () {
                            setState(() {
                              _state = const ValidationState(outcome: ValidationOutcome.idle);
                            });
                          },
                    child: const Text('Clear'),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

