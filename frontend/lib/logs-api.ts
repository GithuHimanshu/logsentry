import axios from 'axios'
import Joi from 'joi'

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000',
})

const batchFields = {
  id: Joi.string().required(),
  filename: Joi.string().required(),
  file_type: Joi.string().required(),
  uploaded_at: Joi.string().isoDate().required(),
  processing_status: Joi.string().required(),
}

const batchSchema = Joi.object(batchFields).unknown(true)
const batchListSchema = Joi.array().items(batchSchema).required()
const uploadResponseSchema = Joi.object({
  ...batchFields,
  success: Joi.boolean().required(),
}).unknown(true)

const uploadFileSchema = Joi.object({
  filename: Joi.string().min(1).required(),
  extension: Joi.string()
    .valid('.log', '.txt', '.pdf', '.docx')
    .required()
    .messages({ 'any.only': 'Choose a .log, .txt, .pdf, or .docx file.' }),
  size: Joi.number()
    .integer()
    .min(1)
    .when('extension', {
      is: Joi.valid('.log', '.txt'),
      then: Joi.number().max(5 * 1024 * 1024).messages({
        'number.max': 'Log and text files must be 5 MB or smaller.',
      }),
      otherwise: Joi.number().max(10 * 1024 * 1024).messages({
        'number.max': 'PDF and DOCX files must be 10 MB or smaller.',
      }),
    })
    .required()
    .messages({
      'number.min': 'The selected file is empty.',
    }),
})

export type LogBatch = {
  id: string
  filename: string
  file_type: string
  uploaded_at: string
  processing_status: string
}

type UploadResponse = LogBatch & {
  success: boolean
}

export async function getLogBatches(): Promise<LogBatch[]> {
  const response = await api.get<unknown>('/api/logs/batches')
  const { error, value } = batchListSchema.validate(response.data)

  if (error) {
    throw new Error(`The API returned an invalid document list: ${error.message}`)
  }

  return value as LogBatch[]
}

export async function uploadLogFile(file: File): Promise<UploadResponse> {
  const extension = file.name.slice(file.name.lastIndexOf('.')).toLowerCase()
  const { error } = uploadFileSchema.validate({
    filename: file.name,
    extension,
    size: file.size,
  })

  if (error) {
    throw new Error(error.details.map((detail) => detail.message).join(' '))
  }

  const formData = new FormData()
  formData.append('file', file)

  const response = await api.post<unknown>('/api/logs/upload', formData)
  const result = uploadResponseSchema.validate(response.data)

  if (result.error) {
    throw new Error(`The API returned an invalid upload response: ${result.error.message}`)
  }

  return result.value as UploadResponse
}

export function getApiError(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const data: unknown = error.response?.data

    if (typeof data === 'object' && data !== null && 'detail' in data) {
      const { detail } = data
      if (typeof detail === 'string') return detail
      if (Array.isArray(detail)) {
        return detail
          .map((item) =>
            typeof item === 'object' && item !== null && 'msg' in item
              ? String(item.msg)
              : String(item),
          )
          .join('; ')
      }
    }

    if (!error.response) {
      return 'Could not reach the LogSentry API. Check that it is running and allows this page through CORS.'
    }

    return error.message
  }

  return error instanceof Error ? error.message : 'Something unexpected happened. Please try again.'
}
