import streamlit as st
import json
import os
import inspect

# --- グローバル定数と初期設定 ---
# Define the data file path
DATA_FILE = "streamlit_voting_data.json"
# シンプルな管理者パスワード
ADMIN_PASSWORD = "admin" 

if 'current_proposal' not in st.session_state:
    st.session_state.current_proposal = "国民による法令廃止請求権（レファレンダム）の導入\n\n改正案の骨子: 一定数以上の有権者の署名があれば、国民が既に成立した法律の廃止について**国民投票（レファレンダム）**を求めることができる制度を導入し、国民の直接的な政治参加を保障する。"
if 'agree_votes' not in st.session_state:
    st.session_state.agree_votes = 0
if 'disagree_votes' not in st.session_state:
    st.session_state.disagree_votes = 0
if 'vote_history' not in st.session_state:
    st.session_state.vote_history = {} # {user_id: "agree" or "disagree"}
if 'VOTING_PERIOD' not in st.session_state:
    st.session_state.VOTING_PERIOD = 7 
if 'APPROVAL_THRESHOLD' not in st.session_state:
    st.session_state.APPROVAL_THRESHOLD = 50 
if 'admin_logged_in' not in st.session_state:
    st.session_state.admin_logged_in = False


# --- データ保存・ロード関数 (変更なし) ---
def save_voting_data():
    """Saves the current voting data, including conditions, to a JSON file."""
    data = {
        "current_proposal": st.session_state.current_proposal,
        "agree_votes": st.session_state.agree_votes,
        "disagree_votes": st.session_state.disagree_votes,
        "vote_history": st.session_state.vote_history, 
        "voting_period": st.session_state.VOTING_PERIOD,
        "approval_threshold": st.session_state.APPROVAL_THRESHOLD
    }
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4) 
    except IOError as e:
        st.error(f"データ保存エラー: {e}")

def load_voting_data():
    """Loads voting data, including conditions, from a JSON file, or initializes if the file doesn't exist."""
    try:
        with open(DATA_FILE, "r") as f:
            data = json.load(f)
            st.session_state.current_proposal = data.get("current_proposal", "国民による法令廃止請求権（レファレンダム）の導入\n\n改正案の骨子: 一定数以上の有権者の署名があれば、国民が既に成立した法律の廃止について**国民投票（レファレンダム）**を求めることができる制度を導入し、国民の直接的な政治参加を保障する。")
            st.session_state.agree_votes = data.get("agree_votes", 0)
            st.session_state.disagree_votes = data.get("disagree_votes", 0)
            st.session_state.vote_history = data.get("vote_history", {})
            st.session_state.VOTING_PERIOD = data.get("voting_period", 7)
            st.session_state.APPROVAL_THRESHOLD = data.get("approval_threshold", 50)
    except (FileNotFoundError, json.JSONDecodeError):
        pass 

def check_approval(agree_votes, disagree_votes, approval_threshold):
    """Checks if the proposal is approved based on vote counts and threshold."""
    total_votes = agree_votes + disagree_votes

    if total_votes == 0:
        return "まだ投票はありません。" 
    else:
        approval_percentage = (agree_votes / total_votes) * 100
        if approval_percentage >= approval_threshold:
            return f"承認されました ({approval_percentage:.2f}%)" 
        else:
            return f"否決されました ({approval_percentage:.2f}%)" 

if 'data_loaded' not in st.session_state:
    load_voting_data()
    st.session_state.data_loaded = True


# --- 管理者ログイン機能のメイン画面への移動 ---
def admin_login_main():
    """管理者の認証UIをメイン画面のフッター（下部）に配置する"""
    st.markdown("---")
    
    if st.session_state.admin_logged_in:
        with st.expander("✅ 管理者としてログイン中", expanded=False):
            st.success("投票履歴は下に表示されています。")
            if st.button("ログアウト", key="admin_logout_btn_main"):
                st.session_state.admin_logged_in = False
                st.rerun()
    else:
        with st.expander("🔑 管理者ログイン", expanded=False): 
            password = st.text_input("パスワード:", type="password", key="admin_pass_main")
            if st.button("ログイン", key="admin_login_btn_main"):
                if password == ADMIN_PASSWORD:
                    st.session_state.admin_logged_in = True
                    st.success("管理者としてログインしました。")
                    st.rerun()
                else:
                    st.error("パスワードが異なります。", icon="🚨")

# --- 投票結果とステータス表示の関数化 ---
def display_voting_results():
    """投票結果と承認ステータスを表示する"""
    st.subheader("投票結果")
    total_votes = st.session_state.agree_votes + st.session_state.disagree_votes

    if total_votes > 0:
        agree_percentage = (st.session_state.agree_votes / total_votes) * 100
        disagree_percentage = (st.session_state.disagree_votes / total_votes) * 100
        
        st.markdown(f"**総投票数: {total_votes} 票**") 
        st.write(f"賛成: **{st.session_state.agree_votes} 票** ({agree_percentage:.2f}%)")
        st.write(f"反対: **{st.session_state.disagree_votes} 票** ({disagree_percentage:.2f}%)")
    else:
        st.write("まだ投票はありません。")

    st.subheader("承認ステータス")
    approval_status = check_approval(st.session_state.agree_votes, st.session_state.disagree_votes, st.session_state.APPROVAL_THRESHOLD)
    st.markdown(f"## **{approval_status}**") 


# --- メインアプリケーションのUI ---

st.title("提案投票アプリケーション")

st.header("現在の提案")
st.write(st.session_state.current_proposal)

# --- 提案設定フォーム ---
with st.form(key='set_proposal_form'):
    st.subheader("新しい提案を設定")
    st.caption("※提案を設定すると、投票結果と履歴はすべてリセットされます。")
    new_proposal_text = st.text_area("新しい提案テキストを入力:", value=st.session_state.current_proposal)
    submit_proposal_button = st.form_submit_button("提案を設定")

    if submit_proposal_button and new_proposal_text != st.session_state.current_proposal:
        st.session_state.current_proposal = new_proposal_text
        st.session_state.agree_votes = 0
        st.session_state.disagree_votes = 0
        st.session_state.vote_history = {} 
        save_voting_data()
        st.success("提案が更新され、投票がリセットされました！")
        st.rerun()


# --- 投票条件設定フォーム ---
with st.form(key='set_conditions_form'):
    st.subheader("投票条件を設定")
    voting_period_input = st.number_input("投票期間 (日数):", min_value=1, value=st.session_state.VOTING_PERIOD, key='voting_period_input_key')
    approval_threshold_input = st.number_input("承認しきい値 (%):", min_value=0, max_value=100, value=st.session_state.APPROVAL_THRESHOLD, key='approval_threshold_input_key')
    submit_conditions_button = st.form_submit_button("条件を設定")

    if submit_conditions_button:
        st.session_state.VOTING_PERIOD = voting_period_input
        st.session_state.APPROVAL_THRESHOLD = approval_threshold_input
        save_voting_data()
        st.success(f"投票条件が更新されました: 期間={st.session_state.VOTING_PERIOD}日, しきい値={st.session_state.APPROVAL_THRESHOLD}%")
        st.rerun()


# --- 投票セクション ---
st.subheader("投票")

user_name = st.text_input("あなたのユーザー名（プロフィールの表示名）を入力して下さい:", key="user_name_input")

query_user_id = st.query_params.get("user")
if query_user_id:
    user_id = query_user_id
    st.info(f"URLパラメータに基づき、あなたのIDは **{user_id}** です。")
elif user_name:
    user_id = user_name
else:
    user_id = None
    st.warning("投票するには、上にユーザー名を入力してください。")


user_has_voted = user_id in st.session_state.vote_history if user_id else False

col1, col2 = st.columns(2)

def handle_vote(vote_type):
    """投票処理を担う関数"""
    if user_id is None:
        st.error("投票を行うには、ユーザー名を入力してください。")
        return

    if user_has_voted:
        st.warning(f"すでに投票済みです。あなたは **{'賛成' if st.session_state.vote_history[user_id] == 'agree' else '反対'}** に投票しています。")
    else:
        st.session_state.vote_history[user_id] = vote_type
        
        if vote_type == 'agree':
            st.session_state.agree_votes += 1
        elif vote_type == 'disagree':
            st.session_state.disagree_votes += 1

        save_voting_data()
        st.success(f"投票を記録しました: {'賛成' if vote_type == 'agree' else '反対'}")
        st.rerun()

# ユーザー名が未入力、または投票済みの場合にボタンを無効化
disable_vote = user_has_voted or (user_id is None)

col1.button("賛成", on_click=handle_vote, args=('agree',), disabled=disable_vote)
col2.button("反対", on_click=handle_vote, args=('disagree',), disabled=disable_vote)

if user_has_voted:
    st.info(f"あなたのID（**{user_id}**）は投票済みとして記録されています。")


# --- 変更点：投票結果とステータス表示を投票セクションの下に移動 ---
display_voting_results() 


# --- 管理者エリア (フッター) ---
admin_login_main()

# --- 管理者画面（投票履歴） ---
if st.session_state.admin_logged_in:
    with st.expander("🗳️ 管理者用：投票履歴の確認（こっそり履歴確認）", expanded=True): 
        if st.session_state.vote_history:
            st.caption("ここでは、各ユーザーIDがどちらに投票したかの履歴を確認できます。")
            sorted_history = sorted(st.session_state.vote_history.items())
            
            history_data = [
                {"ユーザーID": user_id, "投票内容": "賛成" if vote == "agree" else "反対"}
                for user_id, vote in sorted_history
            ]
            st.dataframe(history_data, use_container_width=True)
        else:
            st.info("まだ投票履歴はありません。")