package models

import (
	"time"

	"github.com/google/uuid"
)

// User represents a user in the system
type User struct {
	ID             uuid.UUID  `json:"id" gorm:"type:uuid;primary_key;"`
	Email          string     `json:"email" gorm:"type:varchar(100);unique_index"`
	Username       string     `json:"username" gorm:"type:varchar(50);unique_index"`
	Password       string     `json:"-" gorm:"type:varchar(100)"`
	FullName       string     `json:"full_name" gorm:"type:varchar(100)"`
	ProfilePicture string     `json:"profile_picture" gorm:"type:varchar(255)"`
	Bio            string     `json:"bio" gorm:"type:text"`
	UserType       string     `json:"user_type" gorm:"type:varchar(20);default:'user'"`
	IsActive       bool       `json:"is_active" gorm:"default:true"`
	CreatedAt      time.Time  `json:"created_at" gorm:"default:CURRENT_TIMESTAMP"`
	UpdatedAt      time.Time  `json:"updated_at" gorm:"default:CURRENT_TIMESTAMP"`
	DeletedAt      *time.Time `json:"-" gorm:"index"`
}

// UserLogin represents the login request
type UserLogin struct {
	Email    string `json:"email" binding:"required,email"`
	Password string `json:"password" binding:"required,min=6"`
}

// UserRegistration represents the registration request
type UserRegistration struct {
	Email     string `json:"email" binding:"required,email"`
	Username  string `json:"username" binding:"required,min=3,max=30"`
	Password  string `json:"password" binding:"required,min=6"`
	FullName  string `json:"full_name" binding:"required"`
	UserType  string `json:"user_type"`
	AcceptTOS bool   `json:"accept_tos" binding:"required"`
}

// TokenResponse represents the token response
type TokenResponse struct {
	AccessToken  string `json:"access_token"`
	RefreshToken string `json:"refresh_token"`
	TokenType    string `json:"token_type"`
	ExpiresIn    int64  `json:"expires_in"` // in seconds
} 