package database

import (
	"time"

	"github.com/google/uuid"
	"gorm.io/gorm"
)

// Base model cho tất cả các entity
type BaseModel struct {
	ID        uuid.UUID      `gorm:"type:uuid;primary_key;default:gen_random_uuid()" json:"id"`
	CreatedAt time.Time      `json:"created_at"`
	UpdatedAt time.Time      `json:"updated_at"`
	DeletedAt gorm.DeletedAt `gorm:"index" json:"-"`
}

// User model
type User struct {
	BaseModel
	Email     string `gorm:"type:varchar(255);uniqueIndex" json:"email"`
	Username  string `gorm:"type:varchar(100);uniqueIndex" json:"username"`
	Password  string `gorm:"type:varchar(255)" json:"-"`
	FirstName string `gorm:"type:varchar(100)" json:"first_name"`
	LastName  string `gorm:"type:varchar(100)" json:"last_name"`
	Role      string `gorm:"type:varchar(50);default:'user'" json:"role"`
}

// ZaloUser model - thông tin người dùng từ Zalo
type ZaloUser struct {
	BaseModel
	ZaloID      string `gorm:"type:varchar(100);uniqueIndex" json:"zalo_id"`
	DisplayName string `gorm:"type:varchar(255)" json:"display_name"`
	Avatar      string `gorm:"type:varchar(255)" json:"avatar"`
	UserID      uuid.UUID `gorm:"type:uuid;index" json:"user_id"`
	User        User `gorm:"foreignKey:UserID" json:"user,omitempty"`
}

// Conversation model
type Conversation struct {
	BaseModel
	Title       string `gorm:"type:varchar(255)" json:"title"`
	UserID      uuid.UUID `gorm:"type:uuid;index" json:"user_id"`
	User        User `gorm:"foreignKey:UserID" json:"user,omitempty"`
	ZaloUserID  uuid.UUID `gorm:"type:uuid;index" json:"zalo_user_id"`
	ZaloUser    ZaloUser `gorm:"foreignKey:ZaloUserID" json:"zalo_user,omitempty"`
	Status      string `gorm:"type:varchar(50);default:'active'" json:"status"`
	LastMessage string `gorm:"type:text" json:"last_message"`
	Messages    []Message `gorm:"foreignKey:ConversationID" json:"messages,omitempty"`
}

// Message model
type Message struct {
	BaseModel
	Content        string `gorm:"type:text" json:"content"`
	SenderType     string `gorm:"type:varchar(50)" json:"sender_type"` // "user" hoặc "assistant"
	SenderID       uuid.UUID `gorm:"type:uuid;index" json:"sender_id"`
	ConversationID uuid.UUID `gorm:"type:uuid;index" json:"conversation_id"`
	Conversation   Conversation `gorm:"foreignKey:ConversationID" json:"-"`
	Status         string `gorm:"type:varchar(50);default:'delivered'" json:"status"`
	Metadata       string `gorm:"type:jsonb" json:"metadata"`
}

// Intent model - lưu trữ ý định người dùng được phát hiện
type Intent struct {
	BaseModel
	Name         string `gorm:"type:varchar(100)" json:"name"`
	Confidence   float64 `gorm:"type:float" json:"confidence"`
	MessageID    uuid.UUID `gorm:"type:uuid;index" json:"message_id"`
	Message      Message `gorm:"foreignKey:MessageID" json:"-"`
}

// Entity model - lưu trữ thực thể được phát hiện trong tin nhắn
type Entity struct {
	BaseModel
	Type        string `gorm:"type:varchar(100)" json:"type"`
	Value       string `gorm:"type:varchar(255)" json:"value"`
	Confidence  float64 `gorm:"type:float" json:"confidence"`
	MessageID   uuid.UUID `gorm:"type:uuid;index" json:"message_id"`
	Message     Message `gorm:"foreignKey:MessageID" json:"-"`
}

// Feedback model - lưu trữ phản hồi của người dùng về trả lời
type Feedback struct {
	BaseModel
	Rating      int `gorm:"type:int" json:"rating"`
	Comment     string `gorm:"type:text" json:"comment"`
	MessageID   uuid.UUID `gorm:"type:uuid;index" json:"message_id"`
	Message     Message `gorm:"foreignKey:MessageID" json:"-"`
	UserID      uuid.UUID `gorm:"type:uuid;index" json:"user_id"`
	User        User `gorm:"foreignKey:UserID" json:"-"`
}

// MLModel model - lưu trữ thông tin mô hình ML đang sử dụng
type MLModel struct {
	BaseModel
	Name        string `gorm:"type:varchar(100)" json:"name"`
	Version     string `gorm:"type:varchar(50)" json:"version"`
	Description string `gorm:"type:text" json:"description"`
	ServiceType string `gorm:"type:varchar(100)" json:"service_type"` // "context-analyzer", "response-generator", etc.
	Status      string `gorm:"type:varchar(50);default:'active'" json:"status"`
}

// Function khởi tạo bảng
func AutoMigrate(db *gorm.DB) error {
	return db.AutoMigrate(
		&User{},
		&ZaloUser{},
		&Conversation{},
		&Message{},
		&Intent{},
		&Entity{},
		&Feedback{},
		&MLModel{},
	)
} 