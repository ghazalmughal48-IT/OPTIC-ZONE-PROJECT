# Real-Time Eyewear,Lens Fitting E-Commerce Platform

# Project Overview

This project is an Eyewear E-Commerce Website developed using HTML, CSS, JavaScript, Python Django, and MongoDB. The website allows users to browse glasses and lenses products, add products to cart, place orders, and perform real-time virtual try-on using webcam integration.
The main feature of this project is the Virtual Try-On System where users can see glasses on their face in real time using computer vision technologies.

# Main Features

# E-Commerce Features

User Registration & Login
Browse Glasses and Lenses
Add to Cart
Remove from Cart
Order Placement

# Virtual Try-On Feature

The system allows users to:
Open webcam
Detect face landmarks
Overlay glasses
Preview products in real time

# Technologies Used in Try-On

Canvas
MediaPipe


# Payment Methods

The project supports:
Checkout uses manual EasyPaisa/JazzCash payment. Customers submit a payment screenshot for admin verification.

# Technologies Used

--> Frontend

HTML
CSS
JavaScript

-->Backend

Python
Django Framework

-->Database

MongoDB

-->Computer Vision

Canvas
MediaPipe


# Project Modules

1. User Management Module

User registration
Login/Logout

2. Product Management Module

Update products
Delete products

3. Cart Management Module

Add to cart
Remove items
Update quantity

4. Order Management Module

Create order
Order confirmation
Order history

5. Payment Module

Manual EasyPaisa / JazzCash Payment Verification

6. Try-On Module

Webcam activation
Face detection
Glasses overlay
Real-time preview

# Database Collections (MongoDB)

Users Collection Stores:

User name
Email
Password
Address

Products Collection Stores:

Product name
Type
Brand
Price
Images

Orders Collection Stores:

Order details
User details
Payment status
Delivery status

Cart Collection Stores:

Cart items
Quantity
Product references

# System Workflow

1. User visits website
2. User browses products
3. User clicks Try-On
4. Webcam opens
5. Face detection starts
6. Glasses overlay on face
7. User adds product to cart
8. User proceeds to checkout
9. Payment is processed
10. Order is confirmed

# Future Enhancements

AI-based recommendations
3d try-on system
Face shape detection
Mobile app integration
Admin analytics dashboard
Authentication
Order Tracking
Real Payment Integration

# Challenges Faced

Real-time face alignment
Glasses positioning accuracy
Payment integration
Webcam optimization

# Conclusion

This project combines e-commerce functionality with computer vision technologies to provide users with a modern shopping experience. The real-time try-on feature helps customers visualize eyewear products before purchasing, improving user satisfaction and online shopping experience.

# Developed By

Real-time Eyewear,Lens Fitting E-Commerce Project Team(OpticZone)
Team member 1: Moeez Ahmad(084563)
Team member 2: Mashhood Nadeem(084545)
Team member 3: Wasiq Ashfaq(084589)
Team member 4: Ghazal Mahmood(084552)
## MongoDB-only architecture

This version intentionally does not use Django's SQL ORM/database. Application data is stored directly in MongoDB database   opticzone_db using PyMongo.

-  users: customer/admin accounts and password hashes
-  products: product catalog and stock
-  orders: orders and delivery/payment status
-  cart: shopping carts
-  contacts: contact messages
-  checkout_sessions: manual checkout drafts and payment-proof submissions
-  payments : payment records


