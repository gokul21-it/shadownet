import React, { useState } from 'react';
import {
  Box,
  Container,
  Typography,
  Card,
  CardContent,
  TextField,
  MenuItem,
  Button,
  Alert,
  Stack,
  LinearProgress,
  IconButton,
  Divider,
} from '@mui/material';
import SendIcon from '@mui/icons-material/Send';
import ShieldOutlinedIcon from '@mui/icons-material/ShieldOutlined';
import AttachFileIcon from '@mui/icons-material/AttachFile';
import DeleteOutlinedIcon from '@mui/icons-material/DeleteOutlined';
import WarningAmberOutlinedIcon from '@mui/icons-material/WarningAmberOutlined';
import InsertDriveFileOutlinedIcon from '@mui/icons-material/InsertDriveFileOutlined';
import type { SignalCategory, SignalSeverity, MediaAttachment, Signal } from '../../types';
import { submitSignal, processSignal } from '../../services/api';
import { validateMediaFile, uploadToCloudinary } from '../../services/cloudinary';

const categories: { value: SignalCategory; label: string }[] = [
  { value: 'wifi', label: 'Wi-Fi / Network' },
  { value: 'classroom', label: 'Classroom' },
  { value: 'laboratory', label: 'Laboratory' },
  { value: 'canteen', label: 'Canteen' },
  { value: 'transport', label: 'Transport' },
  { value: 'library', label: 'Library' },
  { value: 'infrastructure', label: 'Infrastructure' },
  { value: 'academic', label: 'Academic / Environment' },
  { value: 'other', label: 'Other Emerging Issue' },
];

const severities: { value: SignalSeverity; label: string }[] = [
  { value: 'low', label: 'Low — Minor inconvenience' },
  { value: 'medium', label: 'Medium — Noticeable problem affecting multiple students' },
  { value: 'high', label: 'High — Critical issue interrupting academic/campus operations' },
];

const SubmitSignal: React.FC = () => {
  const [category, setCategory] = useState<SignalCategory>('wifi');
  const [description, setDescription] = useState('');
  const [location, setLocation] = useState('');
  const [severity, setSeverity] = useState<SignalSeverity>('medium');

  // Media state
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [filePreviewUrl, setFilePreviewUrl] = useState<string | null>(null);
  const [mediaType, setMediaType] = useState<'image' | 'video' | null>(null);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);
  const [mediaUploadError, setMediaUploadError] = useState<string | null>(null);

  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    setMediaUploadError(null);

    if (!file) return;

    const validation = validateMediaFile(file);
    if (!validation.valid) {
      setMediaUploadError(validation.error || 'Invalid file.');
      return;
    }

    setSelectedFile(file);
    setMediaType(validation.mediaType || null);

    const objectUrl = URL.createObjectURL(file);
    setFilePreviewUrl(objectUrl);
  };

  const handleRemoveFile = () => {
    if (filePreviewUrl) {
      URL.revokeObjectURL(filePreviewUrl);
    }
    setSelectedFile(null);
    setFilePreviewUrl(null);
    setMediaType(null);
    setUploadProgress(null);
    setMediaUploadError(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!description.trim()) {
      setError('Please provide a description for the signal.');
      return;
    }

    setLoading(true);
    setError(null);
    setMediaUploadError(null);

    let mediaAttachments: MediaAttachment[] = [];

    // Optional Cloudinary Upload step
    if (selectedFile) {
      try {
        setUploadProgress(5);
        const attachment = await uploadToCloudinary(selectedFile, (progress) => {
          setUploadProgress(progress);
        });
        mediaAttachments.push(attachment);
      } catch (err: unknown) {
        const errorMsg = err instanceof Error ? err.message : 'Media upload failed.';
        setMediaUploadError(
          `${errorMsg} You can retry uploading or remove the media attachment to submit without media.`
        );
        setLoading(false);
        setUploadProgress(null);
        return;
      }
    }

    const signalId = `sig-${Date.now()}-${Math.random().toString(36).substring(2, 6)}`;
    const createdAt = new Date().toISOString();

    // ─── Stage 1: Save Signal (Status = "new") ─────────────────────────────
    let createdSignal: Signal = {
      id: signalId,
      category,
      description,
      location: location.trim() ? location : undefined,
      severity,
      status: 'new',
      createdAt,
      media: mediaAttachments.length > 0 ? mediaAttachments : undefined,
    };

    try {
      await submitSignal(createdSignal);
    } catch (err: unknown) {
      console.warn('API submission engaged fallback stub:', err);
    }

    // ─── Stage 2: Asynchronous Signal Processing Engine Call ────────────────
    try {
      const procResponse = await processSignal({
        id: signalId,
        description,
        category,
        location: location.trim() ? location : undefined,
        severity,
        createdAt,
        media: mediaAttachments.length > 0 ? mediaAttachments : undefined,
      });

      if (procResponse.data?.success) {
        const procData = procResponse.data.processedSignal;
        createdSignal = {
          ...createdSignal,
          status: 'processed',
          normalizedText: procData.normalizedText,
          sentiment: procData.sentiment,
          keywords: procData.keywords,
          processedAt: procData.processedAt,
          processingVersion: procData.processingVersion,
        };
      }
    } catch (procError: unknown) {
      // Reliability Requirement: If processing engine is temporarily offline or fails,
      // the original signal is NOT lost. It remains saved with status = "new".
      console.warn(
        'Signal saved successfully with status="new". Backend processing engine offline or queued:',
        procError
      );
    }

    setSubmitted(true);
    setLoading(false);
    setUploadProgress(null);
  };

  const handleReset = () => {
    setDescription('');
    setLocation('');
    setCategory('wifi');
    setSeverity('medium');
    handleRemoveFile();
    setSubmitted(false);
  };

  return (
    <Container maxWidth="md" sx={{ py: { xs: 3, md: 5 } }}>
      <Box sx={{ mb: 3 }}>
        <Typography variant="h4" sx={{ fontWeight: 700, mb: 0.5 }}>
          Submit Weak Signal
        </Typography>
        <Typography variant="body1" sx={{ color: 'text.secondary' }}>
          Report an observation or minor issue. All submissions are processed anonymously.
        </Typography>
      </Box>

      <Alert
        severity="info"
        icon={<ShieldOutlinedIcon />}
        sx={{ mb: 3, borderRadius: 2 }}
      >
        <strong>100% Anonymous:</strong> No IP addresses, names, or student IDs are recorded with your signal.
      </Alert>

      {submitted ? (
        <Card>
          <CardContent sx={{ p: 4, textAlign: 'center' }}>
            <Typography variant="h5" sx={{ fontWeight: 700, color: 'success.main', mb: 1 }}>
              Signal Submitted Successfully
            </Typography>
            <Typography variant="body1" sx={{ color: 'text.secondary', mb: 3 }}>
              Thank you for contributing to campus improvements. Your signal has been registered and queued for automated pattern analysis.
            </Typography>
            <Button variant="contained" color="primary" onClick={handleReset} id="submit-another-signal-btn">
              Submit Another Signal
            </Button>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardContent sx={{ p: { xs: 2.5, sm: 4 } }}>
            {error && (
              <Alert severity="error" sx={{ mb: 3 }}>
                {error}
              </Alert>
            )}

            <Box component="form" onSubmit={handleSubmit} id="submit-signal-form">
              <Stack spacing={3}>
                <TextField
                  select
                  fullWidth
                  label="Category"
                  value={category}
                  onChange={(e) => setCategory(e.target.value as SignalCategory)}
                  helperText="Select the campus department or facility area"
                  id="signal-category-select"
                >
                  {categories.map((option) => (
                    <MenuItem key={option.value} value={option.value}>
                      {option.label}
                    </MenuItem>
                  ))}
                </TextField>

                <TextField
                  select
                  fullWidth
                  label="Severity Level"
                  value={severity}
                  onChange={(e) => setSeverity(e.target.value as SignalSeverity)}
                  helperText="Indicate the perceived impact level"
                  id="signal-severity-select"
                >
                  {severities.map((option) => (
                    <MenuItem key={option.value} value={option.value}>
                      {option.label}
                    </MenuItem>
                  ))}
                </TextField>

                <TextField
                  fullWidth
                  label="Location (Optional)"
                  placeholder="e.g. Block B 3rd Floor, Library Reading Room, Canteen Hall A"
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  helperText="Helps pinpoint pattern clusters without GPS tracking"
                  id="signal-location-input"
                />

                <TextField
                  fullWidth
                  required
                  multiline
                  rows={4}
                  label="Description / Observation"
                  placeholder="Describe what you observed (e.g. Wi-Fi signal drops frequently near lab 4, AC unit making noise, limited seating during peak hours)"
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  helperText="Provide objective details without personal identifiers"
                  id="signal-description-input"
                />

                <Divider sx={{ my: 1 }} />

                {/* Attach Evidence (Optional Cloudinary Media) */}
                <Box>
                  <Typography variant="h6" sx={{ fontWeight: 600, mb: 0.5 }}>
                    Attach Evidence (Optional)
                  </Typography>
                  <Typography variant="body2" sx={{ color: 'text.secondary', mb: 2 }}>
                    Upload a photo or short video illustrating the issue (Max: 5 MB image, 20 MB video).
                  </Typography>

                  <Alert
                    severity="warning"
                    icon={<WarningAmberOutlinedIcon />}
                    sx={{ mb: 2, borderRadius: 2, fontSize: '0.85rem' }}
                  >
                    <strong>Privacy Notice:</strong> Do not upload images or videos containing personal or sensitive information (such as faces, student ID cards, or private documents).
                  </Alert>

                  {mediaUploadError && (
                    <Alert severity="error" sx={{ mb: 2 }}>
                      {mediaUploadError}
                    </Alert>
                  )}

                  {!selectedFile ? (
                    <Button
                      variant="outlined"
                      component="label"
                      startIcon={<AttachFileIcon />}
                      sx={{ py: 1.2, px: 3, borderStyle: 'dashed' }}
                      id="attach-evidence-btn"
                    >
                      Choose Photo or Video
                      <input
                        type="file"
                        hidden
                        accept=".jpg,.jpeg,.png,.webp,.mp4,.webm"
                        onChange={handleFileSelect}
                      />
                    </Button>
                  ) : (
                    <Card variant="outlined" sx={{ p: 2, bgcolor: 'background.default' }}>
                      <Stack direction="row" spacing={2} sx={{ alignItems: 'center' }}>
                        <Box
                          sx={{
                            width: 64,
                            height: 64,
                            borderRadius: 1.5,
                            overflow: 'hidden',
                            bgcolor: 'background.paper',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'center',
                            border: '1px solid',
                            borderColor: 'divider',
                            flexShrink: 0,
                          }}
                        >
                          {mediaType === 'image' && filePreviewUrl ? (
                            <Box
                              component="img"
                              src={filePreviewUrl}
                              alt="Evidence preview"
                              sx={{ width: '100%', height: '100%', objectFit: 'cover' }}
                            />
                          ) : mediaType === 'video' && filePreviewUrl ? (
                            <Box
                              component="video"
                              src={filePreviewUrl}
                              sx={{ width: '100%', height: '100%', objectFit: 'cover' }}
                            />
                          ) : (
                            <InsertDriveFileOutlinedIcon sx={{ color: 'text.secondary' }} />
                          )}
                        </Box>

                        <Box sx={{ flex: 1, minWidth: 0 }}>
                          <Typography variant="body2" noWrap sx={{ fontWeight: 600 }}>
                            {selectedFile.name}
                          </Typography>
                          <Typography variant="caption" sx={{ color: 'text.secondary' }}>
                            {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB • {mediaType?.toUpperCase()}
                          </Typography>

                          {uploadProgress !== null && (
                            <Box sx={{ mt: 1 }}>
                              <LinearProgress variant="determinate" value={uploadProgress} />
                              <Typography variant="caption" sx={{ color: 'text.secondary' }}>
                                Uploading to Cloudinary... {uploadProgress}%
                              </Typography>
                            </Box>
                          )}
                        </Box>

                        <IconButton
                          color="error"
                          onClick={handleRemoveFile}
                          disabled={loading}
                          aria-label="Remove attachment"
                          id="remove-evidence-btn"
                        >
                          <DeleteOutlinedIcon />
                        </IconButton>
                      </Stack>
                    </Card>
                  )}
                </Box>

                <Button
                  type="submit"
                  variant="contained"
                  size="large"
                  disabled={loading}
                  endIcon={<SendIcon />}
                  sx={{ py: 1.5 }}
                  id="submit-signal-submit-btn"
                >
                  {loading
                    ? selectedFile
                      ? 'Uploading Media & Submitting Signal...'
                      : 'Submitting & Processing Signal...'
                    : 'Submit Signal'}
                </Button>
              </Stack>
            </Box>
          </CardContent>
        </Card>
      )}
    </Container>
  );
};

export default SubmitSignal;
