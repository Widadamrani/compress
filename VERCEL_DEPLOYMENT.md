# Deploying to Vercel

This guide walks you through deploying the Video Compressor app to Vercel.

## Prerequisites

1. A [Vercel](https://vercel.com/) account
2. [Vercel CLI](https://vercel.com/docs/cli) installed (optional, but recommended)
3. [Git](https://git-scm.com/) installed

## Deployment Steps

### Option 1: Using Vercel CLI (Recommended)

1. Install Vercel CLI if you haven't already:
   ```
   npm install -g vercel
   ```

2. Login to Vercel:
   ```
   vercel login
   ```

3. Navigate to the project directory:
   ```
   cd compress
   ```

4. Deploy to Vercel:
   ```
   vercel
   ```

5. Follow the CLI prompts to complete deployment.

### Option 2: Using Vercel Dashboard

1. Push your project to a Git repository (GitHub, GitLab, or Bitbucket).

2. Log in to [Vercel Dashboard](https://vercel.com/dashboard).

3. Click "Import Project".

4. Choose "Import Git Repository" and select your repository.

5. Configure your project:
   - Framework Preset: Other
   - Root Directory: `compress` (if your project is in a subdirectory)
   - Build Command: Leave empty
   - Output Directory: Leave empty

6. Click "Deploy".

## Important Notes for Vercel Deployment

### Serverless Limitations

1. **File Size Limits**: Vercel has a 50MB limit for uploads in the free plan. The app has been modified to warn users about large files.

2. **Execution Time**: Serverless functions have a timeout (10-60 seconds depending on your plan). Large video processing may time out.

3. **Storage**: Files in `/tmp` are temporary and will be deleted after execution. Long-term storage requires integration with services like AWS S3 or similar.

### Scaling Options

For production use with larger videos:

1. **Upgrade to a paid Vercel plan** for higher limits.

2. **Integrate with cloud storage** like AWS S3 for file persistence.

3. **Use a dedicated server** for processing very large videos.

## Configuration Options

You can customize the deployment by creating a `.env` file with the following variables:

```
MAX_FILE_SIZE=50000000  # 50MB default
MAX_DURATION=600        # 10 minutes
```

## Troubleshooting

1. **"Function Invocation Failed"**: This usually indicates the serverless function timed out. Try a smaller file or lower quality setting.

2. **CORS Issues**: If you're getting CORS errors, ensure your client is making requests to the correct domain.

3. **Missing FFmpeg**: If you encounter FFmpeg errors, contact Vercel support as some binary executions may require special permissions.
