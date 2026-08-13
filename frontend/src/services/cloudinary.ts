import axios from 'axios';
import type { MediaAttachment } from '../types';

const CLOUD_NAME = import.meta.env.VITE_CLOUDINARY_CLOUD_NAME;
const UPLOAD_PRESET = import.meta.env.VITE_CLOUDINARY_UPLOAD_PRESET;

// ─── File Limits & Allowed Types ─────────────────────────────────────────────

const MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024;   // 5 MB
const MAX_VIDEO_SIZE_BYTES = 20 * 1024 * 1024;  // 20 MB

const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];
const ALLOWED_VIDEO_TYPES = ['video/mp4', 'video/webm'];

export interface ValidationResult {
  valid: boolean;
  error?: string;
  mediaType?: 'image' | 'video';
}

/**
 * Validates file size and format before uploading.
 */
export function validateMediaFile(file: File): ValidationResult {
  const fileType = file.type.toLowerCase();

  if (ALLOWED_IMAGE_TYPES.includes(fileType)) {
    if (file.size > MAX_IMAGE_SIZE_BYTES) {
      return {
        valid: false,
        error: `Image size exceeds maximum limit of 5 MB (selected file is ${(file.size / (1024 * 1024)).toFixed(1)} MB).`,
      };
    }
    return { valid: true, mediaType: 'image' };
  }

  if (ALLOWED_VIDEO_TYPES.includes(fileType)) {
    if (file.size > MAX_VIDEO_SIZE_BYTES) {
      return {
        valid: false,
        error: `Video size exceeds maximum limit of 20 MB (selected file is ${(file.size / (1024 * 1024)).toFixed(1)} MB).`,
      };
    }
    return { valid: true, mediaType: 'video' };
  }

  return {
    valid: false,
    error: 'Unsupported file format. Allowed formats: JPG, PNG, WEBP for images; MP4, WEBM for videos.',
  };
}

/**
 * Uploads evidence media to Cloudinary using an unsigned upload preset.
 * No API secrets are exposed in the browser.
 */
export async function uploadToCloudinary(
  file: File,
  onProgress?: (progressPercent: number) => void
): Promise<MediaAttachment> {
  if (!CLOUD_NAME || !UPLOAD_PRESET) {
    throw new Error(
      'Cloudinary configuration is missing. Please configure VITE_CLOUDINARY_CLOUD_NAME and VITE_CLOUDINARY_UPLOAD_PRESET in your environment.'
    );
  }

  const validation = validateMediaFile(file);
  if (!validation.valid || !validation.mediaType) {
    throw new Error(validation.error || 'Invalid file selected.');
  }

  const resourceType = validation.mediaType; // 'image' or 'video'
  const targetFolder = `shadownet/signals/${resourceType}s`;

  const formData = new FormData();
  formData.append('file', file);
  formData.append('upload_preset', UPLOAD_PRESET);
  formData.append('folder', targetFolder);

  const endpoint = `https://api.cloudinary.com/v1_1/${CLOUD_NAME}/${resourceType}/upload`;

  try {
    const response = await axios.post(endpoint, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total && onProgress) {
          const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(percent);
        }
      },
    });

    const data = response.data;

    const attachment: MediaAttachment = {
      id: `media-${Date.now()}-${Math.random().toString(36).substring(2, 7)}`,
      type: resourceType,
      url: data.secure_url || data.url,
      publicId: data.public_id,
      resourceType: resourceType,
      uploadedAt: new Date().toISOString(),
    };

    return attachment;
  } catch (error: unknown) {
    if (axios.isAxiosError(error) && error.response?.data?.error?.message) {
      throw new Error(`Cloudinary Upload Error: ${error.response.data.error.message}`);
    }
    throw new Error('Failed to upload media file. Please check your internet connection and try again.');
  }
}
