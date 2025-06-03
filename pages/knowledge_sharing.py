import streamlit as st
import pandas as pd
import numpy as np
import datetime
import random
import plotly.express as px
import plotly.graph_objects as go
import re

def app():
    st.title("Farmer Knowledge Sharing Platform")
    st.write("Connect, collaborate, and share agricultural knowledge with farmers across Sri Lanka.")
    
    # Initialize session state for knowledge sharing platform
    if 'posts' not in st.session_state:
        st.session_state.posts = sample_posts()
    
    if 'current_user' not in st.session_state:
        st.session_state.current_user = "Farmer_" + str(random.randint(1000, 9999))
    
    if 'comments' not in st.session_state:
        st.session_state.comments = sample_comments()
    
    # Navigation tabs for different sections
    tab1, tab2, tab3, tab4 = st.tabs(["Knowledge Feed", "Share Knowledge", "Communities", "My Contributions"])
    
    with tab1:
        render_knowledge_feed()
    
    with tab2:
        render_knowledge_sharing()
    
    with tab3:
        render_communities()
    
    with tab4:
        render_my_contributions()

def render_knowledge_feed():
    st.subheader("Knowledge Feed")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        category_filter = st.selectbox(
            "Filter by Category",
            ["All Categories", "Crop Management", "Pest Control", "Water Management", 
             "Soil Health", "Market Insights", "Technology", "Climate Adaptation"]
        )
    
    with col2:
        region_filter = st.selectbox(
            "Filter by Region",
            ["All Regions", "Central", "Eastern", "North Central", "Northern", 
             "North Western", "Sabaragamuwa", "Southern", "Uva", "Western"]
        )
    
    with col3:
        sort_by = st.selectbox(
            "Sort By",
            ["Latest", "Most Upvoted", "Most Discussed"]
        )
    
    # Apply filters
    filtered_posts = st.session_state.posts.copy()
    
    if category_filter != "All Categories":
        filtered_posts = [post for post in filtered_posts if post["category"] == category_filter]
    
    if region_filter != "All Regions":
        filtered_posts = [post for post in filtered_posts if post["region"] == region_filter]
    
    # Sort posts
    if sort_by == "Latest":
        filtered_posts.sort(key=lambda x: x["date"], reverse=True)
    elif sort_by == "Most Upvoted":
        filtered_posts.sort(key=lambda x: x["upvotes"], reverse=True)
    elif sort_by == "Most Discussed":
        filtered_posts.sort(key=lambda x: len(get_comments_for_post(x["id"])), reverse=True)
    
    # Display posts
    if not filtered_posts:
        st.info("No posts found matching your filters. Try different criteria or create a new post.")
    
    for i, post in enumerate(filtered_posts):
        with st.expander(f"{post['title']} - by {post['author']} ({format_date(post['date'])})", expanded=(i == 0)):
            st.markdown(f"**Category**: {post['category']} | **Region**: {post['region']}")
            st.markdown(post["content"])
            
            # Display any images if available
            if "image" in post and post["image"]:
                st.image(post["image"], caption=f"Image shared by {post['author']}")
            
            # Post metrics
            col1, col2, col3 = st.columns([1, 1, 2])
            
            with col1:
                upvote_button = st.button(f"👍 Upvote ({post['upvotes']})", key=f"upvote_{post['id']}")
                if upvote_button:
                    post['upvotes'] += 1
                    st.experimental_rerun()
            
            with col2:
                bookmark_button = st.button("🔖 Save", key=f"save_{post['id']}")
                if bookmark_button:
                    st.success("Post saved to your bookmarks")
            
            # Comments section
            st.markdown("### Comments")
            post_comments = get_comments_for_post(post["id"])
            
            for comment in post_comments:
                st.markdown(f"""
                <div style="border-left: 2px solid #ccc; padding-left: 10px; margin-bottom: 10px;">
                    <p><strong>{comment['author']}</strong> • {format_date(comment['date'])}</p>
                    <p>{comment['content']}</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Add comment
            new_comment = st.text_area("Add a comment", key=f"comment_{post['id']}")
            if st.button("Post Comment", key=f"post_comment_{post['id']}"):
                if new_comment:
                    add_comment(post["id"], new_comment)
                    st.success("Comment added successfully!")
                    st.experimental_rerun()
                else:
                    st.warning("Please enter a comment")

def render_knowledge_sharing():
    st.subheader("Share Your Knowledge")
    st.write("Contribute your agricultural expertise and experiences with the farming community")
    
    # Post creation form
    with st.form("knowledge_post_form"):
        post_title = st.text_input("Title")
        
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox(
                "Category",
                ["Crop Management", "Pest Control", "Water Management", 
                "Soil Health", "Market Insights", "Technology", "Climate Adaptation"]
            )
        
        with col2:
            region = st.selectbox(
                "Region",
                ["Central", "Eastern", "North Central", "Northern", 
                "North Western", "Sabaragamuwa", "Southern", "Uva", "Western"]
            )
            
        post_content = st.text_area("Share your knowledge, experience or question", height=200)
        
        # Optional image upload
        st.write("Add an image (optional)")
        image_file = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"])
        
        # Tags
        tags = st.text_input("Tags (comma separated)")
        
        submit_button = st.form_submit_button("Share Knowledge")
        
        if submit_button:
            if post_title and post_content:
                # Create new post
                new_post = {
                    "id": len(st.session_state.posts) + 1,
                    "title": post_title,
                    "author": st.session_state.current_user,
                    "date": datetime.datetime.now(),
                    "content": post_content,
                    "category": category,
                    "region": region,
                    "tags": [tag.strip() for tag in tags.split(",")] if tags else [],
                    "upvotes": 0,
                    "image": image_file  # In a real app, you would save this to storage
                }
                
                # Add to posts
                st.session_state.posts.append(new_post)
                st.success("Your knowledge has been shared successfully!")
                st.balloons()
            else:
                st.error("Please provide both title and content for your post.")

def render_communities():
    st.subheader("Farming Communities")
    st.write("Join specialized farming communities to connect with like-minded farmers")
    
    # Sample communities
    communities = [
        {
            "name": "Rice Farmers of Sri Lanka",
            "members": 1248,
            "description": "A community dedicated to rice cultivation techniques, challenges, and innovations specific to Sri Lankan conditions.",
            "topics": ["Rice Varieties", "Disease Management", "Irrigation Techniques"]
        },
        {
            "name": "Organic Farming Network",
            "members": 756,
            "description": "Discuss organic farming practices, certification processes, and market opportunities for organic produce.",
            "topics": ["Composting", "Biological Pest Control", "Organic Certification"]
        },
        {
            "name": "Tea Growers Association",
            "members": 892,
            "description": "For tea plantation owners and workers to share best practices in tea cultivation and processing.",
            "topics": ["Tea Varieties", "Pruning Techniques", "Weather Challenges"]
        },
        {
            "name": "Young Farmers Initiative",
            "members": 513,
            "description": "A platform for young and new farmers to learn, innovate, and adopt modern farming techniques.",
            "topics": ["Agri-Tech", "Startup Funding", "Modern Practices"]
        },
        {
            "name": "Drought Resilience Community",
            "members": 437,
            "description": "Strategies and techniques for farming in drought-prone areas of Sri Lanka.",
            "topics": ["Water Conservation", "Drought-Resistant Crops", "Irrigation Systems"]
        }
    ]
    
    # Display communities
    col1, col2 = st.columns(2)
    
    for i, community in enumerate(communities):
        with col1 if i % 2 == 0 else col2:
            with st.container():
                st.markdown(f"""
                <div style="border: 1px solid #ddd; border-radius: 5px; padding: 15px; margin-bottom: 20px;">
                    <h3>{community['name']}</h3>
                    <p><strong>{community['members']}</strong> members</p>
                    <p>{community['description']}</p>
                    <p><strong>Topics:</strong> {', '.join(community['topics'])}</p>
                </div>
                """, unsafe_allow_html=True)
                
                col_join, col_view = st.columns([1, 1])
                with col_join:
                    st.button("Join Community", key=f"join_{i}")
                with col_view:
                    st.button("View Discussions", key=f"view_{i}")
    
    # Create community section
    with st.expander("Create a New Community"):
        with st.form("create_community"):
            community_name = st.text_input("Community Name")
            community_description = st.text_area("Description")
            community_topics = st.text_input("Main Topics (comma separated)")
            
            submitted = st.form_submit_button("Create Community")
            if submitted:
                if community_name and community_description:
                    st.success(f"Community '{community_name}' created successfully!")
                    st.info("In a full implementation, this would add the community to the database and make it available to other users.")
                else:
                    st.error("Please provide both a name and description for your community.")

def render_my_contributions():
    st.subheader("My Contributions")
    st.write("View and manage your knowledge contributions")
    
    # Filter own posts
    my_posts = [post for post in st.session_state.posts if post["author"] == st.session_state.current_user]
    
    # Stats
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Contributions", len(my_posts))
    
    with col2:
        total_upvotes = sum(post["upvotes"] for post in my_posts)
        st.metric("Total Upvotes", total_upvotes)
    
    with col3:
        # Count comments on my posts
        my_post_ids = [post["id"] for post in my_posts]
        comments_on_my_posts = [comment for comment in st.session_state.comments 
                               if comment["post_id"] in my_post_ids]
        st.metric("Comments Received", len(comments_on_my_posts))
    
    # Display own posts with edit/delete options
    st.markdown("### My Shared Knowledge")
    
    if not my_posts:
        st.info("You haven't shared any knowledge yet. Go to the 'Share Knowledge' tab to make your first contribution!")
    
    for post in my_posts:
        with st.expander(post["title"], expanded=False):
            st.markdown(f"**Posted on:** {format_date(post['date'])}")
            st.markdown(f"**Category:** {post['category']} | **Region:** {post['region']}")
            st.markdown(post["content"])
            
            # Post metrics
            st.markdown(f"**Upvotes:** {post['upvotes']}")
            
            comments = get_comments_for_post(post["id"])
            st.markdown(f"**Comments:** {len(comments)}")
            
            # Edit and delete buttons
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Edit Post", key=f"edit_{post['id']}"):
                    st.session_state.edit_post_id = post["id"]
                    # In a full implementation, this would open an edit form
                    st.info("In a full implementation, this would allow you to edit the post.")
            
            with col2:
                if st.button("Delete Post", key=f"delete_{post['id']}"):
                    # Ask for confirmation
                    st.warning("Are you sure you want to delete this post? This action cannot be undone.")
                    if st.button("Confirm Delete", key=f"confirm_delete_{post['id']}"):
                        # Remove post
                        st.session_state.posts = [p for p in st.session_state.posts if p["id"] != post["id"]]
                        # Remove associated comments
                        st.session_state.comments = [c for c in st.session_state.comments if c["post_id"] != post["id"]]
                        st.success("Post deleted successfully!")
                        st.experimental_rerun()

# Helper functions
def format_date(date):
    """Format datetime for display"""
    if isinstance(date, datetime.datetime):
        # If it's today, show time only
        if date.date() == datetime.datetime.now().date():
            return f"Today at {date.strftime('%H:%M')}"
        
        # For yesterday
        elif date.date() == (datetime.datetime.now() - datetime.timedelta(days=1)).date():
            return f"Yesterday at {date.strftime('%H:%M')}"
        
        # Otherwise show full date
        else:
            return date.strftime("%b %d, %Y")
    return str(date)

def get_comments_for_post(post_id):
    """Get comments for a specific post"""
    return [comment for comment in st.session_state.comments if comment["post_id"] == post_id]

def add_comment(post_id, content):
    """Add a new comment to a post"""
    new_comment = {
        "id": len(st.session_state.comments) + 1,
        "post_id": post_id,
        "author": st.session_state.current_user,
        "date": datetime.datetime.now(),
        "content": content
    }
    st.session_state.comments.append(new_comment)

def sample_posts():
    """Generate sample posts for demonstration"""
    return [
        {
            "id": 1,
            "title": "Effective Water Management During Dry Season",
            "author": "RiceFarmer_123",
            "date": datetime.datetime.now() - datetime.timedelta(days=2),
            "content": "I've been experimenting with alternate wetting and drying (AWD) technique for rice cultivation to save water. By allowing the field to dry out to a certain level before re-irrigating, I've reduced my water usage by about 30% without affecting yields. Has anyone else tried this method in the Central region?",
            "category": "Water Management",
            "region": "Central",
            "tags": ["water conservation", "rice cultivation", "irrigation"],
            "upvotes": 24,
            "image": None
        },
        {
            "id": 2,
            "title": "Natural Pest Control Methods for Vegetable Gardens",
            "author": "OrganicGrower",
            "date": datetime.datetime.now() - datetime.timedelta(days=5),
            "content": "After struggling with aphids on my vegetable crops, I've developed a natural pest control spray using neem oil, garlic, and mild soap. Mix 2 tablespoons of neem oil with 1 tablespoon of liquid soap in 1 liter of water. Add 5 crushed garlic cloves and let it sit overnight. Strain and spray on affected plants early morning or late evening. This has been extremely effective for my chili plants and brinjals.",
            "category": "Pest Control",
            "region": "Western",
            "tags": ["organic farming", "natural remedies", "pest management"],
            "upvotes": 42,
            "image": None
        },
        {
            "id": 3,
            "title": "Soil Health Improvement Using Local Resources",
            "author": "SoilScientist",
            "date": datetime.datetime.now() - datetime.timedelta(days=10),
            "content": "I've been restoring degraded soil on my farm using locally available resources. A mixture of cow manure, rice husks, and coconut coir has significantly improved soil structure and water retention. After 6 months of application, I'm seeing earthworm populations increase and better crop establishment. The key is to let the mixture compost properly before application.",
            "category": "Soil Health",
            "region": "North Central",
            "tags": ["soil improvement", "composting", "sustainable farming"],
            "upvotes": 31,
            "image": None
        },
        {
            "id": 4,
            "title": "Market Price Trends for Vegetables - May 2025",
            "author": "MarketAnalyst",
            "date": datetime.datetime.now() - datetime.timedelta(hours=16),
            "content": "Based on my observations at the Dambulla Economic Center, vegetable prices are showing interesting trends this month. Tomato prices have increased by 15% due to reduced supply from Nuwara Eliya. Beans and carrots remain stable. However, there's a surplus of bitter gourd causing prices to drop by 20%. Farmers might want to hold off on bitter gourd cultivation for the next planting cycle.",
            "category": "Market Insights",
            "region": "Central",
            "tags": ["market trends", "vegetables", "pricing"],
            "upvotes": 18,
            "image": None
        },
        {
            "id": 5,
            "title": "Climate-Smart Farming Techniques That Worked For Me",
            "author": "ClimateAwareGrower",
            "date": datetime.datetime.now() - datetime.timedelta(days=7),
            "content": "With the increasingly unpredictable rainfall patterns, I've implemented several climate adaptation strategies on my farm. Diversifying crops has been key - I now grow drought-resistant varieties alongside traditional crops. I've also installed simple rainwater harvesting systems that have made a huge difference during dry spells. Another effective practice has been mulching with coconut husks to reduce evaporation and suppress weeds.",
            "category": "Climate Adaptation",
            "region": "Southern",
            "tags": ["climate change", "adaptation", "diversification"],
            "upvotes": 37,
            "image": None
        }
    ]

def sample_comments():
    """Generate sample comments for demonstration"""
    return [
        {
            "id": 1,
            "post_id": 1,
            "author": "WaterResearcher",
            "date": datetime.datetime.now() - datetime.timedelta(days=1, hours=6),
            "content": "I've been using AWD in the Northern Province with great results. One tip: use a perforated pipe inserted into the soil to monitor water levels below the surface - it makes it much easier to determine when to irrigate."
        },
        {
            "id": 2,
            "post_id": 1,
            "author": "PaddyFarmer2",
            "date": datetime.datetime.now() - datetime.timedelta(hours=23),
            "content": "How often do you end up irrigating with this method during peak dry season? I'm concerned about cracking soil in my heavy clay fields."
        },
        {
            "id": 3,
            "post_id": 2,
            "author": "GardenGuru",
            "date": datetime.datetime.now() - datetime.timedelta(days=4),
            "content": "I use a similar mixture but add chili powder to it. Seems to deter larger pests as well. Have you tried adding chili to your spray?"
        },
        {
            "id": 4,
            "post_id": 3,
            "author": "CompostKing",
            "date": datetime.datetime.now() - datetime.timedelta(days=9),
            "content": "This is excellent advice. I've found that adding some charcoal from coconut shells (biochar) to the mix enhances nutrient retention as well."
        },
        {
            "id": 5,
            "post_id": 3,
            "author": "FarmingNewbie",
            "date": datetime.datetime.now() - datetime.timedelta(days=7),
            "content": "How long do you typically compost the mixture before application? And do you use a specific ratio of the ingredients?"
        },
        {
            "id": 6,
            "post_id": 4,
            "author": "VegetableFarmer",
            "date": datetime.datetime.now() - datetime.timedelta(hours=10),
            "content": "Thank you for this insight. I was planning to plant bitter gourd next week, but will reconsider now. Any suggestions for alternative crops with better market outlook?"
        },
        {
            "id": 7,
            "post_id": 5,
            "author": "DroughtSurvivor",
            "date": datetime.datetime.now() - datetime.timedelta(days=5),
            "content": "Which drought-resistant varieties have performed best for you? I'm looking to diversify my own farm in similar ways."
        }
    ]