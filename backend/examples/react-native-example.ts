// Ejemplo de integración con React Native
// Requiere: expo-image-picker o react-native-image-picker

import * as ImagePicker from "expo-image-picker";

const API_URL = "https://tu-servidor.com/api/v1";

interface ValidationResponse {
  success: boolean;
  data?: {
    request_id: string;
    status: "approved" | "rejected" | "manual_review";
    scores: { overall: number; ocr: number; face: number };
    dni_valid: boolean;
    extracted: {
      dni?: string;
      nombre?: string;
      nacimiento?: string;
      sexo?: string;
    };
  };
  error?: { code: number; message: string };
  timestamp: string;
}

async function pickImage(): Promise<string | null> {
  const result = await ImagePicker.launchCameraAsync({
    mediaTypes: ImagePicker.MediaTypeOptions.Images,
    base64: true,
    quality: 0.8,
  });

  if (result.canceled || !result.assets[0].base64) return null;
  return result.assets[0].base64;
}

export async function validarIdentidad(): Promise<ValidationResponse> {
  // 1. Capturar foto del DNI
  const dniBase64 = await pickImage();
  if (!dniBase64) throw new Error("No se capturó la foto del DNI");

  // 2. Capturar selfie
  const selfieBase64 = await pickImage();
  if (!selfieBase64) throw new Error("No se capturó la selfie");

  // 3. Enviar a la API
  const response = await fetch(`${API_URL}/validar/base64`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      documento: dniBase64,
      selfie: selfieBase64,
    }),
  });

  return response.json();
}

// Uso en un componente:
//
// const resultado = await validarIdentidad();
// if (resultado.success && resultado.data.status === "approved") {
//   // Identidad verificada
// }
