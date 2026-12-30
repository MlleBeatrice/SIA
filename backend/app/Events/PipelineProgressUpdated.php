<?php

namespace App\Events;

use Illuminate\Broadcasting\Channel;
use Illuminate\Broadcasting\InteractsWithSockets;
use Illuminate\Broadcasting\PrivateChannel;
use Illuminate\Contracts\Broadcasting\ShouldBroadcast;
use Illuminate\Foundation\Events\Dispatchable;
use Illuminate\Queue\SerializesModels;

/**
 * PipelineProgressUpdated
 *
 * Broadcast to the user's private channel via Laravel Reverb.
 * The frontend subscribes to "private-pipeline.{courseId}" to receive
 * real-time step updates ("L'IA extrait les notions...", etc.)
 */
class PipelineProgressUpdated implements ShouldBroadcast
{
    use Dispatchable, InteractsWithSockets, SerializesModels;

    public function __construct(
        public readonly int    $courseId,
        public readonly int    $userId,
        public readonly string $step,
        public readonly string $stepLabel,
        public readonly int    $progress,
        public readonly string $status,
        public readonly string $message,
    ) {}

    public function broadcastOn(): array
    {
        return [
            new PrivateChannel("pipeline.{$this->courseId}"),
        ];
    }

    public function broadcastAs(): string
    {
        return 'pipeline.progress';
    }

    public function broadcastWith(): array
    {
        return [
            'course_id'  => $this->courseId,
            'step'       => $this->step,
            'step_label' => $this->stepLabel,
            'progress'   => $this->progress,
            'status'     => $this->status,
            'message'    => $this->message,
            'timestamp'  => now()->toIso8601String(),
        ];
    }
}
