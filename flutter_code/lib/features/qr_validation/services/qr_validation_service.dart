import 'package:cloud_firestore/cloud_firestore.dart';

import '../models/validation_state.dart';

class QrValidationService {
  QrValidationService({FirebaseFirestore? firestore})
      : _firestore = firestore ?? FirebaseFirestore.instance;

  final FirebaseFirestore _firestore;

  Future<ValidationOutcome> validateAndRedeem(String code) async {
    final query = await _firestore
        .collection('qrcodes')
        .where('code', isEqualTo: code)
        .limit(1)
        .get();

    if (query.docs.isEmpty) {
      return ValidationOutcome.invalid;
    }

    final docRef = query.docs.first.reference;

    return _firestore.runTransaction<ValidationOutcome>((tx) async {
      final snap = await tx.get(docRef);
      final status = (snap.data()?['status'] as String?)?.toLowerCase();

      if (status == 'redeemed') {
        return ValidationOutcome.redeemed;
      }
      if (status != 'unused') {
        return ValidationOutcome.error;
      }

      tx.update(docRef, {
        'status': 'redeemed',
        'redeemed_at': FieldValue.serverTimestamp(),
      });
      return ValidationOutcome.granted;
    });
  }
}

