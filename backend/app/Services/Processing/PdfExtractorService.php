<?php

namespace App\Services\Processing;

use Illuminate\Support\Facades\Storage;
use Illuminate\Support\Facades\Log;
use RuntimeException;

/**
 * PdfExtractorService
 *
 * Extracts text from PDF files stored in R2.
 * Uses smalot/pdfparser (PHP native) for standard PDFs.
 * Validates file before processing: size limit, MIME type, no active content.
 */
class PdfExtractorService
{
    private const MAX_SIZE_BYTES = 10 * 1024 * 1024; // 10 MB
    private const ALLOWED_MIMES  = ['application/pdf'];

    /**
     * Extract text from a PDF stored in R2.
     *
     * @param string $r2Path R2 storage path of the PDF
     * @return string Extracted plain text
     * @throws RuntimeException
     */
    public function extractFromR2(string $r2Path): string
    {
        // Download the file from R2 to a temp location
        $tempPath = tempnam(sys_get_temp_dir(), 'sia_pdf_');

        try {
            $fileContents = Storage::disk('r2')->get($r2Path);

            if ($fileContents === null) {
                throw new RuntimeException('Fichier introuvable dans le stockage.');
            }

            // Check file size
            if (strlen($fileContents) > self::MAX_SIZE_BYTES) {
                throw new RuntimeException('Le fichier dépasse la limite de 10 Mo autorisée.');
            }

            file_put_contents($tempPath, $fileContents);

            return $this->extractFromPath($tempPath);

        } finally {
            if (file_exists($tempPath)) {
                unlink($tempPath);
            }
        }
    }

    /**
     * Extract text from a local temp file path.
     */
    public function extractFromPath(string $filePath): string
    {
        $this->validateFile($filePath);

        try {
            $parser = new \Smalot\PdfParser\Parser();
            $pdf    = $parser->parseFile($filePath);
            $text   = $pdf->getText();

            if (empty(trim($text))) {
                throw new RuntimeException(
                    'Aucun texte extrait du PDF. Le fichier est peut-être un scan sans texte sélectionnable.'
                );
            }

            return $this->cleanText($text);

        } catch (\Exception $e) {
            Log::error('PDF extraction failed', ['error' => $e->getMessage()]);

            if ($e instanceof RuntimeException) {
                throw $e;
            }

            throw new RuntimeException(
                'L\'extraction du texte a échoué. Vérifiez que le PDF contient du texte sélectionnable.'
            );
        }
    }

    // -------------------------------------------------------------------------
    // Private helpers
    // -------------------------------------------------------------------------

    private function validateFile(string $filePath): void
    {
        // Check file exists
        if (! file_exists($filePath)) {
            throw new RuntimeException('Fichier temporaire introuvable.');
        }

        // Check file size
        $size = filesize($filePath);
        if ($size > self::MAX_SIZE_BYTES) {
            throw new RuntimeException('Le fichier dépasse la limite de 10 Mo autorisée.');
        }

        // Validate real MIME type (not just the extension)
        $finfo = finfo_open(FILEINFO_MIME_TYPE);
        $mime  = finfo_file($finfo, $filePath);
        finfo_close($finfo);

        if (! in_array($mime, self::ALLOWED_MIMES)) {
            throw new RuntimeException("Type de fichier non autorisé : {$mime}. Seuls les PDFs sont acceptés.");
        }

        // Check for active content (basic check for JavaScript in PDF)
        $content = file_get_contents($filePath, false, null, 0, 4096);
        if (str_contains($content, '/JavaScript') || str_contains($content, '/JS ')) {
            throw new RuntimeException('Ce PDF contient du contenu actif (JavaScript) et ne peut pas être traité.');
        }
    }

    private function cleanText(string $text): string
    {
        // Normalize whitespace
        $text = preg_replace('/\s+/', ' ', $text);
        // Remove null bytes
        $text = str_replace("\0", '', $text);
        // Remove excessive line breaks
        $text = preg_replace('/(\n\s*){3,}/', "\n\n", $text);
        // Trim
        return trim($text);
    }
}
