import 'song.dart';

class RecommendResponse {
  const RecommendResponse({
    required this.detectedEmotion,
    required this.mode,
    required this.category,
    required this.targetEmotions,
    required this.requestedLimit,
    required this.count,
    required this.recommendations,
    this.confidence = 0.0,
    this.probabilities = const {},
    this.inputText = '',
    this.classifier = '',
  });

  final String detectedEmotion;
  final String mode;
  final String category;
  final List<String> targetEmotions;
  final int requestedLimit;
  final int count;
  final List<Song> recommendations;
  final double confidence;
  final Map<String, double> probabilities;
  final String inputText;
  final String classifier;

  factory RecommendResponse.fromJson(Map<String, dynamic> json) {
    final rawSongs = json['recommendations'] as List<dynamic>? ?? [];
    return RecommendResponse(
      detectedEmotion: json['detected_emotion'] as String? ?? '',
      mode: json['mode'] as String? ?? '',
      category: json['category'] as String? ?? '',
      targetEmotions: List<String>.from(json['target_emotions'] as List? ?? []),
      requestedLimit: json['requested_limit'] as int? ?? rawSongs.length,
      count: json['count'] as int? ?? rawSongs.length,
      recommendations: rawSongs
          .map((item) => Song.fromJson(item as Map<String, dynamic>))
          .toList(),
      confidence: (json['confidence'] as num?)?.toDouble() ?? 0.0,
      probabilities: {
        for (final entry
            in (json['probabilities'] as Map<String, dynamic>? ?? {}).entries)
          entry.key: (entry.value as num).toDouble(),
      },
      inputText: json['input_text'] as String? ?? '',
      classifier: json['classifier'] as String? ?? '',
    );
  }
}
