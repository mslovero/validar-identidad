import React, {useState} from 'react';
import {
  ActivityIndicator,
  Alert,
  Image,
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';
import {launchCamera, launchImageLibrary} from 'react-native-image-picker';

const API_URL = 'http://10.0.2.2:9000/api/v1';

type ValidationResult = {
  request_id: string;
  status: 'approved' | 'rejected' | 'manual_review';
  scores: {overall: number; ocr: number; face: number};
  dni_valid: boolean;
  extracted: {
    dni?: string;
    nombre?: string;
    nacimiento?: string;
    sexo?: string;
  };
};

function App(): React.JSX.Element {
  const [dniImage, setDniImage] = useState<string | null>(null);
  const [selfieImage, setSelfieImage] = useState<string | null>(null);
  const [dniUri, setDniUri] = useState<string | null>(null);
  const [selfieUri, setSelfieUri] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ValidationResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const pickImage = (type: 'dni' | 'selfie') => {
    const options = {
      mediaType: 'photo' as const,
      includeBase64: true,
      quality: 0.8 as const,
      maxWidth: 1280,
      maxHeight: 1280,
    };

    const callback = (response: any) => {
      if (response.didCancel || response.errorCode) return;
      const asset = response.assets?.[0];
      if (!asset?.base64) return;

      if (type === 'dni') {
        setDniImage(asset.base64);
        setDniUri(asset.uri);
      } else {
        setSelfieImage(asset.base64);
        setSelfieUri(asset.uri);
      }
      setResult(null);
      setError(null);
    };

    Alert.alert('Seleccionar imagen', '', [
      {text: 'Camara', onPress: () => launchCamera(options, callback)},
      {text: 'Galeria', onPress: () => launchImageLibrary(options, callback)},
      {text: 'Cancelar', style: 'cancel'},
    ]);
  };

  const validar = async () => {
    if (!dniImage || !selfieImage) {
      Alert.alert('Error', 'Necesitas capturar ambas imagenes');
      return;
    }

    setLoading(true);
    setResult(null);
    setError(null);

    try {
      const response = await fetch(`${API_URL}/validar/base64`, {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          documento: dniImage,
          selfie: selfieImage,
        }),
      });

      const json = await response.json();

      if (json.success) {
        setResult(json.data);
      } else {
        setError(json.error?.message || 'Error desconocido');
      }
    } catch (e: any) {
      setError(`Error de conexion: ${e.message}`);
    } finally {
      setLoading(false);
    }
  };

  const reset = () => {
    setDniImage(null);
    setSelfieImage(null);
    setDniUri(null);
    setSelfieUri(null);
    setResult(null);
    setError(null);
  };

  const statusColor =
    result?.status === 'approved'
      ? '#22c55e'
      : result?.status === 'rejected'
        ? '#ef4444'
        : '#f59e0b';

  return (
    <View style={styles.container}>
      <StatusBar barStyle="light-content" backgroundColor="#1e293b" />
      <ScrollView contentContainerStyle={styles.scroll}>
        <Text style={styles.title}>Validador de Identidad</Text>

        <View style={styles.imageRow}>
          <TouchableOpacity
            style={styles.imageBox}
            onPress={() => pickImage('dni')}>
            {dniUri ? (
              <Image source={{uri: dniUri}} style={styles.preview} />
            ) : (
              <View style={styles.placeholder}>
                <Text style={styles.placeholderIcon}>🪪</Text>
                <Text style={styles.placeholderText}>Foto DNI</Text>
              </View>
            )}
          </TouchableOpacity>

          <TouchableOpacity
            style={styles.imageBox}
            onPress={() => pickImage('selfie')}>
            {selfieUri ? (
              <Image source={{uri: selfieUri}} style={styles.preview} />
            ) : (
              <View style={styles.placeholder}>
                <Text style={styles.placeholderIcon}>🤳</Text>
                <Text style={styles.placeholderText}>Selfie</Text>
              </View>
            )}
          </TouchableOpacity>
        </View>

        <TouchableOpacity
          style={[
            styles.button,
            (!dniImage || !selfieImage || loading) && styles.buttonDisabled,
          ]}
          onPress={validar}
          disabled={!dniImage || !selfieImage || loading}>
          {loading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.buttonText}>Validar Identidad</Text>
          )}
        </TouchableOpacity>

        {error && (
          <View style={styles.errorBox}>
            <Text style={styles.errorText}>{error}</Text>
          </View>
        )}

        {result && (
          <View style={styles.resultBox}>
            <View style={[styles.statusBadge, {backgroundColor: statusColor}]}>
              <Text style={styles.statusText}>
                {result.status === 'approved'
                  ? 'APROBADO'
                  : result.status === 'rejected'
                    ? 'RECHAZADO'
                    : 'REVISION MANUAL'}
              </Text>
            </View>

            <View style={styles.scoresRow}>
              <ScoreItem label="General" value={result.scores.overall} />
              <ScoreItem label="OCR" value={result.scores.ocr} />
              <ScoreItem label="Facial" value={result.scores.face} />
            </View>

            {result.extracted.dni && (
              <View style={styles.dataSection}>
                <Text style={styles.dataTitle}>Datos extraidos</Text>
                {result.extracted.dni && (
                  <DataRow label="DNI" value={result.extracted.dni} />
                )}
                {result.extracted.nombre && (
                  <DataRow label="Nombre" value={result.extracted.nombre} />
                )}
                {result.extracted.nacimiento && (
                  <DataRow
                    label="Nacimiento"
                    value={result.extracted.nacimiento}
                  />
                )}
                {result.extracted.sexo && (
                  <DataRow label="Sexo" value={result.extracted.sexo} />
                )}
              </View>
            )}

            <TouchableOpacity style={styles.resetButton} onPress={reset}>
              <Text style={styles.resetText}>Nueva validacion</Text>
            </TouchableOpacity>
          </View>
        )}
      </ScrollView>
    </View>
  );
}

function ScoreItem({label, value}: {label: string; value: number}) {
  const pct = Math.round(value * 100);
  const color = pct >= 75 ? '#22c55e' : pct >= 50 ? '#f59e0b' : '#ef4444';
  return (
    <View style={styles.scoreItem}>
      <Text style={[styles.scoreValue, {color}]}>{pct}%</Text>
      <Text style={styles.scoreLabel}>{label}</Text>
    </View>
  );
}

function DataRow({label, value}: {label: string; value: string}) {
  return (
    <View style={styles.dataRow}>
      <Text style={styles.dataLabel}>{label}</Text>
      <Text style={styles.dataValue}>{value}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {flex: 1, backgroundColor: '#0f172a'},
  scroll: {padding: 20, paddingBottom: 40},
  title: {
    fontSize: 24,
    fontWeight: '700',
    color: '#f8fafc',
    textAlign: 'center',
    marginVertical: 20,
  },
  imageRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  imageBox: {
    width: '48%',
    aspectRatio: 0.75,
    borderRadius: 12,
    overflow: 'hidden',
    backgroundColor: '#1e293b',
    borderWidth: 2,
    borderColor: '#334155',
    borderStyle: 'dashed',
  },
  preview: {width: '100%', height: '100%', resizeMode: 'cover'},
  placeholder: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  placeholderIcon: {fontSize: 40, marginBottom: 8},
  placeholderText: {fontSize: 14, color: '#94a3b8'},
  button: {
    backgroundColor: '#3b82f6',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
    marginBottom: 20,
  },
  buttonDisabled: {backgroundColor: '#334155'},
  buttonText: {color: '#fff', fontSize: 18, fontWeight: '600'},
  errorBox: {
    backgroundColor: '#7f1d1d',
    padding: 16,
    borderRadius: 12,
    marginBottom: 20,
  },
  errorText: {color: '#fca5a5', fontSize: 14, textAlign: 'center'},
  resultBox: {
    backgroundColor: '#1e293b',
    borderRadius: 16,
    padding: 20,
    alignItems: 'center',
  },
  statusBadge: {
    paddingHorizontal: 24,
    paddingVertical: 10,
    borderRadius: 24,
    marginBottom: 20,
  },
  statusText: {color: '#fff', fontSize: 16, fontWeight: '700'},
  scoresRow: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    width: '100%',
    marginBottom: 20,
  },
  scoreItem: {alignItems: 'center'},
  scoreValue: {fontSize: 28, fontWeight: '700'},
  scoreLabel: {fontSize: 12, color: '#94a3b8', marginTop: 4},
  dataSection: {
    width: '100%',
    borderTopWidth: 1,
    borderTopColor: '#334155',
    paddingTop: 16,
  },
  dataTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#e2e8f0',
    marginBottom: 12,
  },
  dataRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 8,
    borderBottomWidth: 1,
    borderBottomColor: '#334155',
  },
  dataLabel: {color: '#94a3b8', fontSize: 14},
  dataValue: {color: '#f1f5f9', fontSize: 14, fontWeight: '500'},
  resetButton: {
    marginTop: 20,
    paddingVertical: 12,
    paddingHorizontal: 24,
    borderRadius: 10,
    borderWidth: 1,
    borderColor: '#3b82f6',
  },
  resetText: {color: '#3b82f6', fontSize: 16, fontWeight: '500'},
});

export default App;
