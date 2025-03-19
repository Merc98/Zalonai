package models

import (
	"time"

	"github.com/google/uuid"
)

// MessageStatus defines the status of a message
type MessageStatus string

const (
	// MessageStatusPending means the message is pending processing
	MessageStatusPending MessageStatus = "pending"
	// MessageStatusProcessing means the message is being processed
	MessageStatusProcessing MessageStatus = "processing"
	// MessageStatusCompleted means the message has been processed
	MessageStatusCompleted MessageStatus = "completed"
	// MessageStatusFailed means the message processing failed
	MessageStatusFailed MessageStatus = "failed"
	// MessageStatusReplied means the message has been replied to
	MessageStatusReplied MessageStatus = "replied"
)

// MessageType defines the type of message
type MessageType string

const (
	// MessageTypeText is a plain text message
	MessageTypeText MessageType = "text"
	// MessageTypeImage is an image message
	MessageTypeImage MessageType = "image"
	// MessageTypeAudio is an audio message
	MessageTypeAudio MessageType = "audio"
	// MessageTypeVideo is a video message
	MessageTypeVideo MessageType = "video"
	// MessageTypeFile is a file message
	MessageTypeFile MessageType = "file"
	// MessageTypeLocation is a location message
	MessageTypeLocation MessageType = "location"
	// MessageTypeContact is a contact message
	MessageTypeContact MessageType = "contact"
	// MessageTypeSticker is a sticker message
	MessageTypeSticker MessageType = "sticker"
)

// MessageSource defines the source of a message
type MessageSource string

const (
	// MessageSourceZalo means the message is from Zalo
	MessageSourceZalo MessageSource = "zalo"
	// MessageSourceMessenger means the message is from Messenger
	MessageSourceMessenger MessageSource = "messenger"
	// MessageSourceTelegram means the message is from Telegram
	MessageSourceTelegram MessageSource = "telegram"
	// MessageSourceSystem means the message is from the system
	MessageSourceSystem MessageSource = "system"
)

// Message represents a message in the system
type Message struct {
	ID            uuid.UUID     `json:"id" gorm:"type:uuid;primary_key;"`
	ConversationID uuid.UUID     `json:"conversation_id" gorm:"type:uuid;index"`
	SenderID      string        `json:"sender_id" gorm:"type:varchar(100);index"` // External ID from platform
	RecipientID   string        `json:"recipient_id" gorm:"type:varchar(100);index"` // External ID from platform
	Content       string        `json:"content" gorm:"type:text"`
	Type          MessageType   `json:"type" gorm:"type:varchar(20)"`
	Source        MessageSource `json:"source" gorm:"type:varchar(20)"`
	Status        MessageStatus `json:"status" gorm:"type:varchar(20)"`
	Metadata      string        `json:"metadata" gorm:"type:jsonb"` // JSON metadata for the message
	IsFromUser    bool          `json:"is_from_user" gorm:"default:false"` // true if sent by user, false if sent by bot/system
	CreatedAt     time.Time     `json:"created_at" gorm:"default:CURRENT_TIMESTAMP"`
	UpdatedAt     time.Time     `json:"updated_at" gorm:"default:CURRENT_TIMESTAMP"`
	DeletedAt     *time.Time    `json:"-" gorm:"index"`
}

// Conversation represents a conversation between users
type Conversation struct {
	ID          uuid.UUID  `json:"id" gorm:"type:uuid;primary_key;"`
	Title       string     `json:"title" gorm:"type:varchar(255)"`
	UserID      uuid.UUID  `json:"user_id" gorm:"type:uuid;index"` // Owner/Primary user of this conversation
	PlatformID  string     `json:"platform_id" gorm:"type:varchar(100);index"` // ID on the platform (Zalo thread ID etc)
	Source      MessageSource `json:"source" gorm:"type:varchar(20)"`
	LastMessage string     `json:"last_message" gorm:"type:text"`
	IsActive    bool       `json:"is_active" gorm:"default:true"`
	Metadata    string     `json:"metadata" gorm:"type:jsonb"` // Additional platform-specific data
	CreatedAt   time.Time  `json:"created_at" gorm:"default:CURRENT_TIMESTAMP"`
	UpdatedAt   time.Time  `json:"updated_at" gorm:"default:CURRENT_TIMESTAMP"`
	DeletedAt   *time.Time `json:"-" gorm:"index"`
}

// ConversationParticipant represents a participant in a conversation
type ConversationParticipant struct {
	ID             uuid.UUID  `json:"id" gorm:"type:uuid;primary_key;"`
	ConversationID uuid.UUID  `json:"conversation_id" gorm:"type:uuid;index"`
	UserID         uuid.UUID  `json:"user_id" gorm:"type:uuid;index"` // Internal user ID if available
	ExternalID     string     `json:"external_id" gorm:"type:varchar(100);index"` // ID on the platform
	Name           string     `json:"name" gorm:"type:varchar(100)"`
	Role           string     `json:"role" gorm:"type:varchar(20);default:'member'"` // admin, member, etc.
	IsActive       bool       `json:"is_active" gorm:"default:true"`
	CreatedAt      time.Time  `json:"created_at" gorm:"default:CURRENT_TIMESTAMP"`
	UpdatedAt      time.Time  `json:"updated_at" gorm:"default:CURRENT_TIMESTAMP"`
	DeletedAt      *time.Time `json:"-" gorm:"index"`
} 