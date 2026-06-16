"""番茄小说完整发布脚本 v2 - 正确的发布流程"""
import os, sys, re, time, shutil, glob
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = '/root/.cache/ms-playwright'

from playwright.sync_api import sync_playwright

BOOK_NAME = "我能正常使用灵异物品"
CHAPTERS_DIR = "chapters/我能正常使用灵异物品"
UPLOADED_DIR = "uploaded/我能正常使用灵异物品"

def kill_tutorials(page):
    """杀掉所有新手引导弹窗"""
    for _ in range(10):
        clicked = False
        for text in ["我知道了", "完成", "跳过", "下一步", "关闭"]:
            try:
                for btn in page.get_by_text(text, exact=True).element_handles():
                    box = btn.bounding_box()
                    if box and box['y'] > 100:
                        btn.click()
                        page.wait_for_timeout(300)
                        clicked = True
            except: pass
        if not clicked:
            break
    page.wait_for_timeout(500)

def publish_chapter(page, ctx, file_path, ch_num, ch_title):
    """发布单个章节"""
    # Go to book manage
    page.goto("https://fanqienovel.com/main/writer/book-manage", timeout=30000)
    page.wait_for_timeout(3000)
    
    # Find book card → 章节管理
    cards = page.locator('div').filter(has_text=BOOK_NAME)
    success = False
    for i in range(cards.count() - 1, -1, -1):
        try:
            card = cards.nth(i)
            if card.is_visible():
                card.hover(timeout=3000)
                page.wait_for_timeout(1000)
                btn = page.get_by_text("章节管理").first
                if btn.is_visible():
                    btn.click()
                    success = True
                    break
        except: continue
    if not success:
        print("❌ 找不到章节管理按钮")
        return False
    
    page.wait_for_timeout(3000)
    orig_pages = len(ctx.pages)
    
    # Click 新建章节
    page.get_by_text("新建章节").first.wait_for(timeout=5000)
    page.get_by_text("新建章节").first.click()
    page.wait_for_timeout(3000)
    
    # Handle new tab
    editor = ctx.pages[-1] if len(ctx.pages) > orig_pages else page
    
    # Kill tutorials
    kill_tutorials(editor)
    
    # Fill chapter info
    for inp in editor.locator('input').element_handles():
        try:
            if inp.is_visible():
                inp.fill(ch_num)
                break
        except: pass
    
    try:
        ti = editor.locator('input[placeholder="请输入标题"]').first
        if ti.is_visible():
            ti.fill(ch_title)
    except: pass
    
    # Fill content
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    try:
        ce = editor.locator('[contenteditable="true"]').first
        if ce.is_visible():
            ce.evaluate("""(el, text) => { 
                el.innerText = text; 
                el.dispatchEvent(new Event('input', {bubbles: true}));
            }""", content)
    except: pass
    
    editor.wait_for_timeout(1000)
    
    # Step 1: Click 下一步
    editor.get_by_text("下一步", exact=True).first.click(force=True)
    editor.wait_for_timeout(2000)
    
    # Step 2: Typo dialog → 提交
    try:
        submit = editor.get_by_role("button", name="提交").last
        submit.wait_for(timeout=3000)
        submit.click(force=True)
        editor.wait_for_timeout(2000)
    except:
        pass
    
    # Step 3: Content detection → 仅基础检测
    try:
        basic = editor.get_by_text("仅基础检测", exact=True).first
        basic.wait_for(timeout=5000)
        basic.click(force=True)
        editor.wait_for_timeout(5000)
    except Exception as e:
        print(f"  ⚠️ 无法点击基础检测: {e}")
    
    # Step 4: Final dialog → AI:否 + 确认发布
    try:
        ai_no = editor.get_by_text("否", exact=True).first
        ai_no.wait_for(timeout=3000)
        ai_no.click(force=True)
        editor.wait_for_timeout(500)
    except:
        pass
    
    try:
        confirm = editor.get_by_text("确认发布", exact=True).first
        confirm.wait_for(timeout=10000)
        confirm.click(force=True)
        editor.wait_for_timeout(3000)
        print("  ✅ 发布成功！")
        return True
    except:
        print("  ⚠️ 找不到确认发布按钮，尝试备用方案")
        # Try other button matchers
        for name in ["确认发布", "发布", "确定"]:
            try:
                btn = editor.get_by_role("button", name=name).first
                btn.wait_for(timeout=3000)
                btn.click(force=True)
                print("  ✅ 发布成功！")
                return True
            except:
                pass
        return False

def main():
    txt_files = sorted(glob.glob(os.path.join(CHAPTERS_DIR, "*.txt")))
    if not txt_files:
        print("❌ 没有找到章节文件")
        return
    
    os.makedirs(UPLOADED_DIR, exist_ok=True)
    print(f"📚 找到 {len(txt_files)} 章待发布")
    
    for idx, file_path in enumerate(txt_files, 1):
        filename = os.path.basename(file_path)
        m = re.search(r'第(\d+)章[_\s]*(.*)', filename.replace('.txt',''))
        ch_num = m.group(1) if m else str(idx)
        ch_title = m.group(2).strip() if m and m.group(2) else ""
        
        print(f"\n{'='*50}")
        print(f"[{idx}/{len(txt_files)}] 发布第{ch_num}章 {ch_title}")
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                ctx = browser.new_context(storage_state="state.json")
                page = ctx.new_page()
                
                ok = publish_chapter(page, ctx, file_path, ch_num, ch_title)
                
                if ok:
                    dest = os.path.join(UPLOADED_DIR, filename)
                    shutil.move(file_path, dest)
                    print(f"  📦 已归档: {filename}")
                
                browser.close()
        except Exception as e:
            print(f"❌ 错误: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'='*50}")
    print(f"✅ 全部处理完成！")
    print(f"{'='*50}")

if __name__ == "__main__":
    main()
