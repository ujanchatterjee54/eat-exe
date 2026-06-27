import os
import json
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from delivery_social.models import CustomerProfile, RestaurantProfile, FoodItem, Post, Comment, Order, OrderItem
from django.utils import timezone
from PIL import Image
import io

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds the database with restaurants, customers, food items, orders, and social posts.'

    def handle(self, *args, **kwargs):
        self.stdout.write("Deleting existing data...")
        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        Comment.objects.all().delete()
        Post.objects.all().delete()
        FoodItem.objects.all().delete()
        CustomerProfile.objects.all().delete()
        RestaurantProfile.objects.all().delete()
        User.objects.all().delete()

        self.stdout.write("Creating superuser account...")
        admin_user = User.objects.create_superuser(
            username="Admin",
            email="admin@example.com",
            phone_number="+91 9999999900",
            is_customer=False,
            is_restaurant=False
        )
        admin_user.set_password("Ad1min!Str@tor")
        admin_user.save()

        self.stdout.write("Creating 5 customer accounts...")
        customers_data = [
            {"username": "customer_alice", "name": "Aarav Mehta", "email": "aarav@example.com", "phone": "+91 9876543210", "address": "Sector 62, Noida", "pin": "201301"},
            {"username": "customer_bob", "name": "Rohan Gupta", "email": "rohan@example.com", "phone": "+91 9123456789", "address": "Koramangala, Bengaluru", "pin": "560034"},
            {"username": "customer_charlie", "name": "Priya Patel", "email": "priya@example.com", "phone": "+91 8888888888", "address": "Salt Lake, Kolkata", "pin": "700091"},
            {"username": "customer_david", "name": "Amit Sen", "email": "amit@example.com", "phone": "+91 7777777777", "address": "Andheri West, Mumbai", "pin": "400053"},
            {"username": "customer_eve", "name": "Ananya Iyer", "email": "ananya@example.com", "phone": "+91 9999999999", "address": "Connaught Place, New Delhi", "pin": "110001"},
        ]
        
        customer_users = []
        for cust in customers_data:
            user = User.objects.create_user(
                username=cust["username"],
                email=cust["email"],
                phone_number=cust["phone"],
                is_customer=True,
                is_restaurant=False
            )
            user.set_password("password123")
            user.save()
            
            CustomerProfile.objects.create(
                user=user,
                name=cust["name"],
                address=cust["address"],
                pin_code=cust["pin"]
            )
            customer_users.append(user)
            self.stdout.write(f"Created Customer: {cust['username']} (PW: password123)")

        self.stdout.write("Creating 5 restaurant accounts...")
        restaurants_data = [
            {
                "username": "bistro_burger", 
                "restaurant_name": "Bistro Burgers & Grill", 
                "email": "bistro@burgers.com", 
                "phone": "+91 9998887771", 
                "address": "Sector 18, Noida", 
                "pin": "201301",
                "menu": [
                    {"name": "Gourmet Cheeseburger", "category": "Burgers", "price": 249.00, "prep_time": 15, "rating": 4.8},
                    {"name": "BBQ Bacon Smash", "category": "Burgers", "price": 299.00, "prep_time": 18, "rating": 4.9},
                    {"name": "Truffle Fries", "category": "Sides", "price": 129.00, "prep_time": 10, "rating": 4.5},
                    {"name": "Craft Milkshake", "category": "Desserts", "price": 149.00, "prep_time": 8, "rating": 4.7}
                ]
            },
            {
                "username": "pizza_palace", 
                "restaurant_name": "Stone Pizza Palace", 
                "email": "contact@pizzapalace.com", 
                "phone": "+91 9998887772", 
                "address": "Indiranagar, Bengaluru", 
                "pin": "560038",
                "menu": [
                    {"name": "Margherita Classica", "category": "Pizza", "price": 299.00, "prep_time": 15, "rating": 4.7},
                    {"name": "Spicy Pepperoni & Honey", "category": "Pizza", "price": 399.00, "prep_time": 15, "rating": 4.9},
                    {"name": "Garlic Dough Knots", "category": "Sides", "price": 119.00, "prep_time": 12, "rating": 4.3},
                    {"name": "Caesar Salad", "category": "Salad", "price": 179.00, "prep_time": 8, "rating": 4.4}
                ]
            },
            {
                "username": "sushi_sakura", 
                "restaurant_name": "Sushi Sakura & Ramen", 
                "email": "sakura@sushi.com", 
                "phone": "+91 9998887773", 
                "address": "Park Street, Kolkata", 
                "pin": "700016",
                "menu": [
                    {"name": "Signature Dragon Roll", "category": "Sushi", "price": 449.00, "prep_time": 20, "rating": 4.8},
                    {"name": "Spicy Tonkotsu Ramen", "category": "Ramen", "price": 349.00, "prep_time": 22, "rating": 4.9},
                    {"name": "Pork Gyoza (6pc)", "category": "Sides", "price": 199.00, "prep_time": 12, "rating": 4.6},
                    {"name": "Matcha Mochi Ice Cream", "category": "Desserts", "price": 149.00, "prep_time": 5, "rating": 4.7}
                ]
            },
            {
                "username": "curry_house", 
                "restaurant_name": "The Royal Curry House", 
                "email": "royal@curryhouse.com", 
                "phone": "+91 9998887774", 
                "address": "Bandra West, Mumbai", 
                "pin": "400050",
                "menu": [
                    {"name": "Butter Chicken with Naan", "category": "Indian", "price": 329.00, "prep_time": 20, "rating": 4.9},
                    {"name": "Paneer Tikka Masala", "category": "Indian", "price": 289.00, "prep_time": 18, "rating": 4.7},
                    {"name": "Vegetable Samosas (3pc)", "category": "Sides", "price": 79.00, "prep_time": 10, "rating": 4.4},
                    {"name": "Garlic Naan", "category": "Sides", "price": 59.00, "prep_time": 8, "rating": 4.8}
                ]
            },
            {
                "username": "sweet_treats", 
                "restaurant_name": "Sweet Treats Patisserie", 
                "email": "hello@sweettreats.com", 
                "phone": "+91 9998887775", 
                "address": "GK 2, New Delhi", 
                "pin": "110048",
                "menu": [
                    {"name": "Red Velvet Cupcake", "category": "Desserts", "price": 89.00, "prep_time": 5, "rating": 4.8},
                    {"name": "Fudge Brownie Sundae", "category": "Desserts", "price": 179.00, "prep_time": 10, "rating": 4.9},
                    {"name": "French Macarons (6pc)", "category": "Desserts", "price": 299.00, "prep_time": 5, "rating": 4.6},
                    {"name": "Iced Vanilla Latte", "category": "Drinks", "price": 149.00, "prep_time": 6, "rating": 4.5}
                ]
            }
        ]

        restaurant_users = []
        restaurant_profiles = []
        for rest in restaurants_data:
            user = User.objects.create_user(
                username=rest["username"],
                email=rest["email"],
                phone_number=rest["phone"],
                is_customer=False,
                is_restaurant=True
            )
            user.set_password("password123")
            user.save()
            
            image_map = {
                "Gourmet Cheeseburger": "menu_images/burger.jpg",
                "BBQ Bacon Smash": "menu_images/bacon_burger.jpg",
                "Truffle Fries": "menu_images/truffle_fries.jpg",
                "Craft Milkshake": "menu_images/milkshake.jpg",
                "Margherita Classica": "menu_images/pizza.jpg",
                "Spicy Pepperoni & Honey": "menu_images/pepperoni_pizza.jpg",
                "Garlic Dough Knots": "menu_images/cupcake.jpg",
                "Caesar Salad": "menu_images/caesar_salad.jpg",
                "Signature Dragon Roll": "menu_images/sushi.jpg",
                "Spicy Tonkotsu Ramen": "menu_images/ramen.jpg",
                "Pork Gyoza (6pc)": "menu_images/sushi.jpg",
                "Matcha Mochi Ice Cream": "menu_images/cupcake.jpg",
                "Butter Chicken with Naan": "menu_images/curry.jpg",
                "Paneer Tikka Masala": "menu_images/curry.jpg",
                "Vegetable Samosas (3pc)": "menu_images/samosa.jpg",
                "Garlic Naan": "menu_images/curry.jpg",
                "Red Velvet Cupcake": "menu_images/cupcake.jpg",
                "Fudge Brownie Sundae": "menu_images/brownie_sundae.jpg",
                "French Macarons (6pc)": "menu_images/macarons.jpg",
                "Iced Vanilla Latte": "menu_images/iced_latte.jpg",
            }
            
            enriched_menu = []
            for item in rest["menu"]:
                item_copy = item.copy()
                item_copy["image"] = "/media/" + image_map.get(item["name"], "")
                enriched_menu.append(item_copy)

            profile = RestaurantProfile.objects.create(
                user=user,
                restaurant_name=rest["restaurant_name"],
                address=rest["address"],
                pin_code=rest["pin"],
                menu_json=json.dumps(enriched_menu)
            )
            
            restaurant_users.append(user)
            restaurant_profiles.append(profile)
            
            # Add food items to database and associate them
            for m_item in rest["menu"]:
                food_item = FoodItem.objects.create(
                    name=m_item["name"],
                    category=m_item["category"],
                    price=m_item["price"],
                    preparation_time=m_item["prep_time"],
                    rating=m_item["rating"],
                    image=image_map.get(m_item["name"])
                )
                food_item.restaurants.add(profile)
                
            self.stdout.write(f"Created Restaurant: {rest['username']} (PW: password123)")

        # Create dummy images locally to serve post uploads
        self.stdout.write("Generating or verifying local images for social posts...")
        os.makedirs("media/post_images", exist_ok=True)
        
        image_files = [
            ("burger.jpg", "#ff5733"),
            ("pizza.jpg", "#ffb800"),
            ("sushi.jpg", "#10b981"),
            ("curry.jpg", "#3b82f6"),
            ("cupcake.jpg", "#a855f7")
        ]
        
        seeded_image_paths = []
        for name, color in image_files:
            path = f"media/post_images/{name}"
            # If the high-quality file doesn't exist, draw a color block
            if not os.path.exists(path):
                img = Image.new('RGB', (400, 300), color=color)
                img.save(path)
            seeded_image_paths.append(f"post_images/{name}")

        self.stdout.write("Creating 20 sample posts...")
        # 10 Customer Posts and 10 Restaurant posts = 20 total
        post_templates = [
            # Customer Posts
            {"author": customer_users[0], "content": "Just ordered the Gourmet Cheeseburger from Bistro Burgers & Grill! Outstanding taste, quick delivery. Highly recommended! 🍔⭐", "img_idx": 0},
            {"author": customer_users[1], "content": "The Margherita pizza from Pizza Palace is the best stone oven pizza in town! The cheese pull is real. 🍕🧀", "img_idx": 1},
            {"author": customer_users[2], "content": "Craving Japanese tonight, so I got the signature Dragon Roll from Sushi Sakura. Masterful preparation! 🍣", "img_idx": 2},
            {"author": customer_users[3], "content": "Tried Butter Chicken from The Royal Curry House today. The spices are perfectly balanced. Comes with fresh warm naan! 🌶️", "img_idx": 3},
            {"author": customer_users[4], "content": "Decided to treat myself to a Fudge Brownie Sundae from Sweet Treats. Best decision I made all day! 🍨🍫", "img_idx": 4},
            {"author": customer_users[0], "content": "Who else agrees that Truffle Fries make any meal 10x better? The ones at Bistro Burgers are legendary. 🍟", "img_idx": 0},
            {"author": customer_users[1], "content": "Ordered late night dinner from Curry House. Delivered under 20 mins! Super impressed by the speed.", "img_idx": None},
            {"author": customer_users[2], "content": "Sweet Treats cupcakes are simply heaven! Bought a dozen Red Velvet ones. Absolutely delicious.", "img_idx": 4},
            {"author": customer_users[3], "content": "Spicy Tonkotsu Ramen is exactly what I needed on this rainy day. Sushi Sakura hits the spot every single time! 🍜🌧️", "img_idx": 2},
            {"author": customer_users[4], "content": "Quick lunch from Pizza Palace - Caesar salad and Garlic knots. Healthy and yummy! 🥗", "img_idx": None},
            
            # Restaurant Posts
            {"author": restaurant_users[0], "content": "Introducing the new BBQ Bacon Smash Burger! Double patty, crispy bacon, house BBQ sauce. Order yours today! 🥓🍔 Only at Bistro Burgers.", "img_idx": 0},
            {"author": restaurant_users[1], "content": "Pizza Night starts now! Use code PIZZA10 on checkout to get 10% off any large Margherita or Pepperoni pizza. 🍕🔥", "img_idx": 1},
            {"author": restaurant_users[2], "content": "Our chefs prepare fresh Sushi daily. Come check out the Sakura specials menu tonight! 🍣🥢", "img_idx": 2},
            {"author": restaurant_users[3], "content": "Fragrant spices, rich cream, and slow-cooked chicken. Our butter chicken is cooked to perfection. Order now! 🇮🇳🍛", "img_idx": 3},
            {"author": restaurant_users[4], "content": "Freshly baked French Macarons are finally back in stock! Assorted flavors including Matcha, Rose, and Salted Caramel. 😋", "img_idx": 4},
            {"author": restaurant_users[0], "content": "Beat the summer heat with our fresh Craft Milkshakes. Available in Classic Vanilla, Dark Chocolate, and Salted Caramel! 🍦🥤", "img_idx": None},
            {"author": restaurant_users[1], "content": "Our stone ovens are preheated and ready! Get fresh, piping hot pizzas delivered right to your doorstep under 25 minutes.", "img_idx": 1},
            {"author": restaurant_users[2], "content": "Ramen fans, try our Spicy Tonkotsu Ramen bowl tonight. Rich pork bone broth simmered for 12 hours. 🍜🤤", "img_idx": None},
            {"author": restaurant_users[3], "content": "Vegetarian favorite: Paneer Tikka Masala. Rich tomato-onion sauce with soft cottage cheese skewers. Order now! 🧀🌱", "img_idx": None},
            {"author": restaurant_users[4], "content": "Need an afternoon pick-me-up? Pair our Iced Vanilla Latte with a fresh Fudge Brownie. The ultimate combo! ☕🍫", "img_idx": None},
        ]
        
        posts = []
        for idx, pt in enumerate(post_templates):
            post = Post.objects.create(
                author=pt["author"],
                content=pt["content"],
                created_at=timezone.now()
            )
            # Attach seeded image if set
            if pt["img_idx"] is not None:
                img_path = seeded_image_paths[pt["img_idx"]]
                post.image = img_path
                post.save()
            posts.append(post)
            self.stdout.write(f"Seeded Post {idx+1}/20")

        # Create likes and comments to make social feel alive
        self.stdout.write("Seeding likes and comments...")
        import random
        for post in posts:
            # Add random likes from customers/restaurants
            all_users = list(customer_users) + list(restaurant_users)
            likes_count = random.randint(1, 6)
            likers = random.sample(all_users, likes_count)
            post.likes.set(likers)
            
            # Add some comments
            comments_count = random.randint(0, 3)
            commenters = random.sample(all_users, comments_count)
            comments_text = [
                "This looks absolutely incredible! 😍",
                "Wow, definitely ordering this next time!",
                "Great review, thanks for sharing!",
                "Looks delicious!",
                "Highly approve of this food choice!",
                "Best thing I've seen all day! 😋"
            ]
            for commenter in commenters:
                Comment.objects.create(
                    post=post,
                    author=commenter,
                    content=random.choice(comments_text),
                    created_at=timezone.now()
                )

        # Create some demo orders so order histories are populated
        self.stdout.write("Seeding some initial customer orders...")
        for i in range(5):
            customer_profile = customer_users[i].customer_profile
            restaurant_profile = restaurant_profiles[i]
            
            # Grab a food item from this restaurant
            food_item = FoodItem.objects.filter(restaurants=restaurant_profile).first()
            if food_item:
                order = Order.objects.create(
                    customer=customer_profile,
                    restaurant=restaurant_profile,
                    total_amount=food_item.price * 2,
                    status=random.choice(['Pending', 'Preparing', 'Out for Delivery', 'Delivered']),
                    created_at=timezone.now() - timezone.timedelta(days=i)
                )
                OrderItem.objects.create(
                    order=order,
                    food_item=food_item,
                    quantity=2,
                    price=food_item.price
                )

        self.stdout.write(self.style.SUCCESS("Database seeding completed successfully!"))
