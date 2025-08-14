from telegram.ext import Application, CommandHandler, CallbackQueryHandler
from telegram import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup
from datetime import datetime, timezone
import asyncio
import sys
import platform
import logging
import os
from supabase import create_client, Client

# Set up logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Configuration - Update these with your actual launch date and details
LAUNCH_DATE = "July 1st, 2025"  # Update this to your actual launch date
CALLS_GROUP_LINK = "https://t.me/+w9TyuFgJ9as5Yjc9"  # Your actual calls group link
CALLS_GROUP_NAME = "Tentia Community"

# Store user IDs who want launch notifications
launch_notification_users = set()

# Supabase Configuration
SUPABASE_URL = ('https://gpgnlljfnxnqnyugacys.supabase.co')
SUPABASE_KEY = ('eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImdwZ25sbGpmbnhucW55dWdhY3lzIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTUxODk2NjIsImV4cCI6MjA3MDc2NTY2Mn0.ECJO9NQbGJOurdeVDiacxpBTETLbXCefiYyDpu71dcE')

# Initialize Supabase client
try:
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    logger.info("Supabase client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Supabase client: {e}")
    supabase = None

# Function to save user to Supabase
async def save_user_to_supabase(user_data):
    """Save user notification registration to Supabase"""
    if not supabase:
        logger.error("Supabase client not initialized")
        return False
    
    try:
        # Insert or update user data
        result = supabase.table('launch_notifications').upsert({
            'user_id': user_data['user_id'],
            'first_name': user_data['first_name'],
            'username': user_data['username'],
            'registered_at': user_data['registered_at'],
            'is_active': True
        }).execute()
        
        logger.info(f"User {user_data['user_id']} saved to Supabase successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error saving user to Supabase: {e}")
        return False

# Coming Soon Button Handler
async def button_callback(update, context):
    """Handle callback queries from inline keyboards"""
    query = update.callback_query
    await query.answer()
    
    if query.data == "notify_launch":
        user_id = query.from_user.id
        user_name = query.from_user.first_name
        username = query.from_user.username if query.from_user.username else None
        
        # Check if user is already registered
        if user_id in launch_notification_users:
            await query.edit_message_text(
                "🔔 <b>Already Registered!</b>\n\n"
                "✅ You're already on our launch notification list!\n\n"
                f"📅 <b>Launch Date:</b> {LAUNCH_DATE}\n\n"
                "We'll notify you as soon as Tentia Bot goes live! 💎"
                , parse_mode='HTML'
            )
            return
        
        # Store user ID for launch notifications
        launch_notification_users.add(user_id)
        
        # Prepare user data for Supabase
        user_data = {
            'user_id': str(user_id),
            'first_name': user_name,
            'username': username,
            'registered_at': datetime.now(timezone.utc).isoformat()
        }
        
        # Save to Supabase
        supabase_success = await save_user_to_supabase(user_data)
        
        # Log the user info
        logger.info(f"Launch notification registered - ID: {user_id}, Name: {user_name}, Username: @{username}")
        
        # Print to console for immediate tracking
        print(f"🔔 NEW LAUNCH NOTIFICATION: {user_name} (@{username}) - ID: {user_id}")
        print(f"📊 Total notifications registered: {len(launch_notification_users)}")
        print(f"💾 Supabase save: {'✅ Success' if supabase_success else '❌ Failed'}")
        
        success_message = (
            "🔔 <b>Launch Notification Set!</b>\n\n"
            "✅ You're now registered for launch notifications!\n\n"
            "You'll be among the first to know when we go live!\n\n"
            f"📅 <b>Expected Launch:</b> {LAUNCH_DATE}\n\n"
            "🚀 <b>What to expect:</b>\n"
            "• Token analysis tools\n"
            "• Smart contract risk assessment\n"
            "• Real-time sentiment tracking\n"
            "• Market signal detection\n\n"
            "Thank you for your interest! 💎"
        )
        
        await query.edit_message_text(success_message, parse_mode='HTML')

# Enhanced Start Command for Launch Period
async def start(update, context):
    try:
        # Create inline keyboard for user engagement
        keyboard = [
            [InlineKeyboardButton("🔔 Notify Me at Launch", callback_data="notify_launch")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        welcome_message = (
            "<b>Tentia Bot — Advanced Token Analysis & Market Monitoring</b>\n\n"            
            "Welcome to <b>Tentia</b> — your all‑in‑one analytics assistant for crypto tokens. Built for traders, analysts, and investors who need accurate, real‑time insights without the noise.\n\n"
            
            "<b>Core Features</b>\n"
            "• Token analysis & scoring system 📊\n"
            "• Smart contract risk check (rug detection) 🛡️\n"
            "• Multi‑timeframe technical analysis\n"
            "• Live sentiment tracking from multiple sources 💬\n"
            "• Market trend & signal detection\n"
            "• Volume surge & volatility alerts 🚀\n\n"
            
            "<b>Premium Features</b>\n"
            "• Advanced token screening & filtering\n"
            "• Priority, fast‑track analysis ⏱️\n"
            "• Early detection of newly launched tokens 🆕\n"
            "• Trading signal notifications 📢\n"
            "• Access to exclusive member insights & strategies\n\n"
            
            "<b>Why Choose Tentia?</b>\n"
            "• Real-time, data‑driven algorithms\n"
            "• Comprehensive risk assessment\n"
            "• Active and informed trading community 🌐\n"
            "• Affordable pricing with high‑value insights\n"
            "• Continuous feature updates with market changes 📅\n\n"
            
            f"📅 <b>Launch Date:</b> {LAUNCH_DATE}\n"
            "💰 <b>Launch Price:</b> 0.2 SOL\n"
            "⭐ <b>Early Access:</b> Lifetime feature updates\n\n"
        )
        
        await update.message.reply_text(
            welcome_message, 
            parse_mode='HTML',
            reply_markup=reply_markup
        )
        
        # Log the interaction
        user = update.effective_user
        logger.info(f"Start command used by: {user.first_name} ({user.id})")
        
    except Exception as e:
        logger.error(f"Start command error: {e}")
        await update.message.reply_text(
            "🤖 <b>Tentia Bot</b>\n\n"
            "Advanced token analysis & market monitoring platform\n\n"
            f"📅 <b>Launch Date:</b> {LAUNCH_DATE}\n\n"
            "Professional trading tools coming soon!",
            parse_mode='HTML'
        )

# Help Command (Optional - you can remove this if you want only /start)
async def help_command(update, context):
    try:
        help_message = (
            "📋 <b>TENTIA BOT</b>\n\n"
            
            "<b>Available Commands:</b>\n"
            "/start - Bot overview and features\n\n"
            
            f"📅 <b>Launch Date:</b> {LAUNCH_DATE}\n\n"
            
            "<b>What we're building:</b>\n"
            "• Token analysis tools\n"
            "• Smart contract risk assessment\n"
            "• Real-time sentiment tracking\n"
            "• Market signal detection\n"
            "• Volume surge alerts\n"
            "• Multi-timeframe technical analysis\n\n"
            
            "Professional trading analysis coming soon."
        )
        await update.message.reply_text(help_message, parse_mode='HTML')
        
    except Exception as e:
        logger.error(f"Help command error: {e}")
        await update.message.reply_text(
            "Help coming soon!\n\n"
            f"Launch date: {LAUNCH_DATE}\n"
            "Stay tuned for Tentia features!",
            parse_mode='HTML'
        )

async def get_notification_stats(update, context):
    """Command to check notification statistics"""
    try:
        # Get stats from Supabase if available
        supabase_count = 0
        if supabase:
            try:
                result = supabase.table('launch_notifications').select('user_id', count='exact').execute()
                supabase_count = len(result.data) if result.data else 0
            except Exception as e:
                logger.error(f"Error getting Supabase stats: {e}")
                
        stats_message = (
            f"📊 <b>Launch Notification Stats</b>\n\n"
            f"👥 <b>Local Count:</b> {len(launch_notification_users)}\n"
            f"💾 <b>Supabase Count:</b> {supabase_count}\n"
            f"📅 <b>Launch Date:</b> {LAUNCH_DATE}\n\n"
        )
        
        # Show recent users from Supabase if available
        if supabase:
            try:
                recent_users = supabase.table('launch_notifications').select('user_id', 'first_name', 'username', 'registered_at').order('registered_at', desc=True).limit(10).execute()
                
                if recent_users.data:
                    stats_message += "<b>Recent Registrations (Supabase):</b>\n"
                    for user in recent_users.data:
                        username_display = f"@{user['username']}" if user['username'] else "No username"
                        stats_message += f"• {user['first_name']} ({username_display}) - ID: {user['user_id']}\n"
                else:
                    stats_message += "<b>Local User IDs:</b>\n"
                    user_list = list(launch_notification_users)
                    for i, uid in enumerate(user_list[:10]):
                        stats_message += f"• {uid}\n"
            except Exception as e:
                logger.error(f"Error fetching recent users: {e}")
                stats_message += f"Error fetching Supabase data: {e}\n"
        else:
            stats_message += "<b>Local User IDs:</b>\n"
            user_list = list(launch_notification_users)
            for i, uid in enumerate(user_list[:10]):
                stats_message += f"• {uid}\n"
            
        await update.message.reply_text(stats_message, parse_mode='HTML')
        
    except Exception as e:
        logger.error(f"Stats command error: {e}")
        await update.message.reply_text("Error retrieving stats.")

# Enhanced error handler
async def error_handler(update, context):
    """Log errors caused by Updates."""
    logger.error(f'Update {update} caused error {context.error}')
    
    if update and update.effective_chat:
        try:
            await context.bot.send_message(
                chat_id=update.effective_chat.id,
                text=f"🔧 We're still in development!\n\nLaunch date: {LAUNCH_DATE}\nStay tuned for amazing features! 🚀",
                parse_mode='HTML'
            )
        except Exception as send_error:
            logger.error(f"Failed to send error message: {send_error}")

# Setup application for launch period
async def setup_application(app):
    """Setup the application with limited commands for launch period"""
    try:
        # Set minimal commands for launch period
        commands = [
            BotCommand("start", "Bot Overview & Features"),
            BotCommand("help", "Commands Guide")
        ]
        await app.bot.set_my_commands(commands)
        
        # Add only essential handlers
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("help", help_command))
        
        # Add callback query handler for buttons
        app.add_handler(CallbackQueryHandler(button_callback))
        
        # Add error handler
        app.add_error_handler(error_handler)
        
        logger.info("Launch version handlers registered successfully")
        
    except Exception as e:
        logger.error(f"Error setting up launch application: {e}")
        raise

# Main function optimized for launch period
def main():
    """Main function for launch version"""
    print("🤖 Tentia Bot - LAUNCH VERSION")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    print(f"📅 Launch Date: {LAUNCH_DATE}")
    print("🔧 Launch Mode: Introduction & Calls Group Building")
    print("📊 Full Features: Coming Soon!")
    print("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━")
    
    # Platform optimization
    if platform.system() == 'Windows':
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    try:
        # Get token from environment variable
        token = os.getenv('TELEGRAM_BOT_TOKEN', '7317093211:AAGTwHOPSQU093H5yv0hF2yidjtG6Vr3sLY')
        
        # Create application with simplified configuration
        app = Application.builder().token(token).build()
        
        print("Setting up launch version...")
        
        async def initialize_and_run():
            try:
                await app.initialize()
                await setup_application(app)
                
                print("✅ Launch version configured successfully!")
                print("🚀 Starting polling... Bot is LIVE!")
                print("📱 Users can now discover what's coming!")
                print(f"📅 Launch countdown: {LAUNCH_DATE}")
                print("\n💡 Press Ctrl+C to stop\n")
                
                await app.start()
                await app.updater.start_polling(drop_pending_updates=True)
                
                # Keep the bot running
                await asyncio.Event().wait()
                
            except Exception as e:
                logger.error(f"Error during bot execution: {e}")
                raise
            finally:
                try:
                    if hasattr(app, 'updater') and app.updater.running:
                        await app.updater.stop()
                    if app.running:
                        await app.stop()
                    await app.shutdown()
                except Exception as cleanup_error:
                    logger.error(f"Error during cleanup: {cleanup_error}")
        
        try:
            asyncio.run(initialize_and_run())
        except KeyboardInterrupt:
            print("\n🛑 Launch version shutdown requested...")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            print(f"❌ Error: {e}")
        finally:
            print("✅ Launch version stopped cleanly")
              
    except Exception as e:
        logger.error(f"Failed to start launch version: {e}")
        print(f"❌ Launch startup failed: {e}")

if __name__ == '__main__':
    main()
